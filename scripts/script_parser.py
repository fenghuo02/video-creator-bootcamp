"""Parse YAML scripts and markdown script files."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


def load_yaml_script(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "scenes" not in data:
        raise ValueError(f"{path}: missing 'scenes' list")
    return data


def parse_markdown_script(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    title = _extract_title(text)
    description = _extract_description(text)
    voiceover = _extract_code_block(text)
    paragraphs = [p.strip() for p in voiceover.split("\n\n") if p.strip()]
    if not paragraphs:
        raise ValueError(f"{path}: no voiceover found in ``` code block")

    scenes = []
    for para in paragraphs:
        scene: dict[str, Any] = {"text": para.replace("\n", " ")}
        if para.startswith("First") or "FOMO" in para:
            scene["card"] = "FOMO"
        elif "revenge" in para.lower():
            scene["card"] = "REVENGE TRADING"
        elif "no plan" in para.lower():
            scene["card"] = "NO PLAN"
        elif "Fix the brain" in para:
            scene["card"] = "Mind Before Money"
        elif "It's not your strategy" in para:
            scene["card"] = "It's not your strategy.\nIt's your brain."
        scenes.append(scene)

    return {
        "title": title or path.stem,
        "description": description or "",
        "voice": "en-US-GuyNeural",
        "channel": "Mind Before Money",
        "keywords": ["FOMO", "revenge", "brain", "gambling", "strategy"],
        "scenes": scenes,
    }


def _extract_title(text: str) -> str | None:
    m = re.search(r"^## YouTube 标题\s*\n\s*\n`(.+?)`", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def _extract_description(text: str) -> str:
    m = re.search(r"^## 描述\s*\n\s*\n(.+?)(?=\n---|\n## )", text, re.MULTILINE | re.DOTALL)
    if not m:
        return ""
    lines = [ln.rstrip() for ln in m.group(1).strip().splitlines()]
    return "\n".join(lines)


def _extract_code_block(text: str) -> str:
    m = re.search(r"## 完整口播稿.*?\n\n```\n(.+?)```", text, re.DOTALL)
    if not m:
        raise ValueError("no ``` voiceover block under ## 完整口播稿")
    return m.group(1).strip()
