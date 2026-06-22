#!/usr/bin/env python3
"""
Faceless YouTube Shorts builder — TTS + text cards + optional B-roll + FFmpeg.

Usage:
  python make_short.py --yaml examples/ep01-traders-lose.yaml
  python make_short.py --markdown ../niches/faceless-behavior-shorts/script-example-01.md
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

from script_parser import load_yaml_script, parse_markdown_script

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CLIPS = ASSETS / "clips"
BGM_DIR = ASSETS / "bgm"
OUTPUT = ROOT / "output"
WORK = ROOT / "output" / ".work"

W, H = 1080, 1920
FPS = 30
ACCENT = (255, 215, 0)  # gold keywords
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a faceless YouTube Short from YAML or markdown.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--yaml", type=Path, help="Path to episode YAML")
    src.add_argument("--markdown", type=Path, help="Path to markdown script (script-example-01 format)")
    parser.add_argument("--slug", default="", help="Output filename slug (default: from title)")
    parser.add_argument("--voice", default="", help="Override edge-tts voice id")
    parser.add_argument("--bgm", type=Path, default=None, help="BGM mp3 path (default: assets/bgm/default.mp3 if exists)")
    parser.add_argument("--bgm-volume", type=float, default=0.12, help="BGM volume vs voice (default 0.12)")
    parser.add_argument("--keep-work", action="store_true", help="Keep intermediate files in output/.work/")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        print("ERROR: ffmpeg not found. Install FFmpeg and add it to PATH.", file=sys.stderr)
        print("  Windows: winget install Gyan.FFmpeg", file=sys.stderr)
        return 1
    if not shutil.which("ffprobe"):
        print("ERROR: ffprobe not found (ships with FFmpeg).", file=sys.stderr)
        return 1

    if args.yaml:
        script_path = args.yaml if args.yaml.is_absolute() else Path(__file__).parent / args.yaml
        spec = load_yaml_script(script_path)
    else:
        md_path = args.markdown if args.markdown.is_absolute() else ROOT / args.markdown
        spec = parse_markdown_script(md_path)

    voice = args.voice or spec.get("voice", "en-US-GuyNeural")
    slug = args.slug or _slugify(spec.get("title", "short"))
    WORK.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)

    print(f"Building: {spec.get('title', slug)}")
    print(f"Voice: {voice} | Scenes: {len(spec['scenes'])}")

    scene_videos = asyncio.run(_build_scenes(spec, voice, slug))
    merged = WORK / f"{slug}_merged.mp4"
    subs = WORK / f"{slug}.ass"
    _concat_videos(scene_videos, merged)
    _build_ass_subs(spec, voice, slug, subs)

    bgm_path = _resolve_bgm(args.bgm)
    voiced = WORK / f"{slug}_voiced.mp4"
    if bgm_path:
        _mix_bgm(merged, bgm_path, args.bgm_volume, voiced)
        final_src = voiced
    else:
        final_src = merged
        print("Note: no BGM — voice-only export")

    final = OUTPUT / f"{slug}.mp4"
    _burn_subs(final_src, subs, final)

    meta = {
        "title": spec.get("title", ""),
        "description": spec.get("description", ""),
        "output": str(final),
        "voice": voice,
        "scenes": len(spec["scenes"]),
    }
    meta_path = OUTPUT / f"{slug}.json"
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    if not args.keep_work:
        for p in WORK.glob(f"{slug}_*"):
            if p.is_file() and p.name != final.name:
                try:
                    p.unlink()
                except OSError:
                    pass

    print(f"\nDone: {final}")
    print(f"Meta: {meta_path}")
    return 0


async def _build_scenes(spec: dict, voice: str, slug: str) -> list[Path]:
    keywords = {k.lower() for k in spec.get("keywords", [])}
    channel = spec.get("channel", "")
    scene_paths: list[Path] = []
    offset_ms = 0
    all_cues: list[tuple[int, int, str]] = []

    for i, scene in enumerate(spec["scenes"]):
        text = scene["text"].strip()
        prefix = f"{slug}_scene{i:02d}"
        audio = WORK / f"{prefix}.mp3"
        vtt = WORK / f"{prefix}.vtt"
        await _tts(text, voice, audio, vtt)

        duration = _probe_duration(audio)
        cues = _parse_vtt(vtt, offset_ms)
        all_cues.extend(cues)
        offset_ms += int(duration * 1000) + 50

        clip_name = scene.get("clip")
        clip_path = CLIPS / clip_name if clip_name else None
        segment = WORK / f"{prefix}.mp4"

        if clip_path and clip_path.is_file():
            _video_from_clip(clip_path, audio, duration, segment)
        else:
            card = scene.get("card") or _auto_card(text, channel, i, len(spec["scenes"]))
            png = WORK / f"{prefix}.png"
            _render_card(card, keywords, png)
            _video_from_image(png, audio, duration, segment)

        scene_paths.append(segment)
        print(f"  scene {i + 1}/{len(spec['scenes'])}  {duration:.1f}s")

    ass_path = WORK / f"{slug}_subs.ass"
    _write_ass(all_cues, ass_path)
    spec["_ass_path"] = str(ass_path)
    return scene_paths


async def _tts(text: str, voice: str, audio_path: Path, vtt_path: Path) -> None:
    communicate = edge_tts.Communicate(text, voice)
    submaker = edge_tts.SubMaker()
    with audio_path.open("wb") as audio_file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_file.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                submaker.create(
                    (chunk["offset"], chunk["duration"]),
                    chunk["text"],
                )
    vtt_path.write_text(submaker.generate(), encoding="utf-8")


def _probe_duration(path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def _parse_vtt(vtt_path: Path, offset_ms: int) -> list[tuple[int, int, str]]:
    content = vtt_path.read_text(encoding="utf-8")
    cues: list[tuple[int, int, str]] = []
    blocks = re.split(r"\n\n+", content.strip())
    for block in blocks:
        lines = block.strip().splitlines()
        if len(lines) < 2 or "-->" not in lines[0]:
            continue
        times, text_lines = lines[0], lines[1:]
        start_s, end_s = times.split("-->")
        start_ms = _ts_to_ms(start_s.strip()) + offset_ms
        end_ms = _ts_to_ms(end_s.strip()) + offset_ms
        text = " ".join(text_lines).strip()
        if text:
            cues.append((start_ms, end_ms, text))
    return cues


def _ts_to_ms(ts: str) -> int:
    h, m, rest = ts.split(":")
    s, ms = rest.split(".")
    return (int(h) * 3600 + int(m) * 60 + int(s)) * 1000 + int(ms.ljust(3, "0")[:3])


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path(r"C:\Windows\Fonts\arialbd.ttf") if bold else Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf") if bold else Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ]
    for path in candidates:
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _render_card(text: str, keywords: set[str], out: Path) -> None:
    img = Image.new("RGB", (W, H), BLACK)
    draw = ImageDraw.Draw(img)
    lines = text.split("\n")
    is_short = max(len(ln) for ln in lines) <= 18 and len(lines) <= 3
    font_size = 96 if is_short and len(lines) == 1 else 72 if is_short else 52
    font = _font(font_size)
    line_height = int(font_size * 1.35)
    total_h = line_height * len(lines)
    y = (H - total_h) // 2

    for line in lines:
        words = line.split()
        if not words:
            y += line_height
            continue
        # Simple center: render whole line; highlight if keyword in line
        line_lower = line.lower()
        color = ACCENT if any(kw in line_lower for kw in keywords) and len(line) < 24 else WHITE
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2
        # Outline
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            draw.text((x + dx, y + dy), line, font=font, fill=BLACK)
        draw.text((x, y), line, font=font, fill=color)
        y += line_height

    img.save(out)


def _auto_card(text: str, channel: str, index: int, total: int) -> str:
    if index == total - 1 and channel:
        return channel
    if len(text) <= 80:
        return text
    return text[:77] + "..."


def _video_from_image(png: Path, audio: Path, duration: float, out: Path) -> None:
    _run_ffmpeg([
        "-loop", "1", "-i", str(png), "-i", str(audio),
        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-t", f"{duration:.3f}",
        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-r", str(FPS), "-y", str(out),
    ])


def _video_from_clip(clip: Path, audio: Path, duration: float, out: Path) -> None:
    _run_ffmpeg([
        "-stream_loop", "-1", "-i", str(clip), "-i", str(audio),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-t", f"{duration:.3f}",
        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=yuv420p",
        "-r", str(FPS), "-y", str(out),
    ])


def _concat_videos(parts: list[Path], out: Path) -> None:
    lst = WORK / "concat_list.txt"
    with lst.open("w", encoding="utf-8") as f:
        for p in parts:
            f.write(f"file '{p.resolve().as_posix()}'\n")
    _run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-y", str(out)])


def _resolve_bgm(explicit: Path | None) -> Path | None:
    if explicit and explicit.is_file():
        return explicit
    default = BGM_DIR / "default.mp3"
    return default if default.is_file() else None


def _mix_bgm(video: Path, bgm: Path, bgm_vol: float, out: Path) -> None:
    dur = _probe_duration(video)
    fade = min(0.2, dur / 10)
    af = (
        f"[1:a]volume={bgm_vol},afade=t=in:st=0:d={fade},"
        f"afade=t=out:st={max(0, dur - fade):.3f}:d={fade}[bgm];"
        f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0[aout]"
    )
    _run_ffmpeg([
        "-i", str(video), "-stream_loop", "-1", "-i", str(bgm),
        "-filter_complex", af, "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}",
        "-y", str(out),
    ])


def _build_ass_subs(spec: dict, voice: str, slug: str, out: Path) -> None:
    src = Path(spec.get("_ass_path", WORK / f"{slug}_subs.ass"))
    if src.is_file():
        shutil.copy(src, out)


def _write_ass(cues: list[tuple[int, int, str]], path: Path) -> None:
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,64,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,2,40,40,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for start_ms, end_ms, text in cues:
        lines.append(
            f"Dialogue: 0,{_ass_ts(start_ms)},{_ass_ts(end_ms)},Default,,0,0,0,,{text}"
        )
    path.write_text("".join(lines), encoding="utf-8")


def _ass_ts(ms: int) -> str:
    s, ms_rem = divmod(ms, 1000)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    cs = int(ms_rem / 10)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _burn_subs(video: Path, subs: Path, out: Path) -> None:
    # Copy subs beside output to avoid Windows path escaping issues in ffmpeg ass filter
    local_subs = out.with_suffix(".ass")
    shutil.copy(subs, local_subs)
    _run_ffmpeg([
        "-i", str(video),
        "-vf", f"ass={local_subs.name}",
        "-c:a", "copy", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-y", str(out),
    ], cwd=out.parent)


def _run_ffmpeg(args: list[str], cwd: Path | None = None) -> None:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", *args]
    subprocess.run(cmd, check=True, cwd=cwd)


def _slugify(title: str) -> str:
    s = re.sub(r"[^\w\s-]", "", title.lower())
    s = re.sub(r"[\s_]+", "-", s).strip("-")
    return s[:60] or "short"


if __name__ == "__main__":
    sys.exit(main())
