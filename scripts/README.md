# Faceless Shorts · 自动化出片

用 **edge-tts（免费英文配音）+ FFmpeg** 从 YAML 或 markdown 脚本生成 **1080×1920** YouTube Short。

---

## 前置依赖

### 1. FFmpeg（必装）

```powershell
winget install Gyan.FFmpeg
```

安装后**重新打开终端**，确认：

```powershell
ffmpeg -version
ffprobe -version
```

### 2. Python 3.10+

```powershell
cd C:\Users\skubo\video-creator-bootcamp\scripts
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 第一条视频（约 2 分钟）

```powershell
cd C:\Users\skubo\video-creator-bootcamp\scripts
.\.venv\Scripts\Activate.ps1
python make_short.py --yaml examples/ep01-traders-lose.yaml
```

输出：

```
output/why-90-of-traders-lose-its-not-the-strategy.mp4
output/why-90-of-traders-lose-its-not-the-strategy.json   ← 标题/描述，复制到 YouTube
```

也可直接从 markdown 脚本生成：

```powershell
python make_short.py --markdown ../niches/faceless-behavior-shorts/script-example-01.md
```

---

## 自定义一集

复制 `examples/ep01-traders-lose.yaml` 为 `examples/ep02.yaml`，改：

| 字段 | 说明 |
|------|------|
| `title` | YouTube 标题 |
| `description` | 发布描述 |
| `voice` | [edge-tts 音色列表](https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=...) 如 `en-US-GuyNeural` |
| `scenes[].text` | 该镜口播（英文） |
| `scenes[].card` | 可选大字屏；不写则自动生成 |
| `scenes[].clip` | 可选，`assets/clips/` 下的 mp4 文件名 |

```powershell
python make_short.py --yaml examples/ep02.yaml --slug ep02-fomo
```

---

## 可选素材

| 目录 | 用途 |
|------|------|
| `assets/clips/` | Pexels CC0 空镜；YAML 里 `clip: xxx.mp4` |
| `assets/bgm/` | 放 `default.mp3`，自动以 12% 音量混音 |

无 BGM / 无 clip 时：**纯文字卡 + 配音 + 字幕**，仍可发布。

---

## 常用参数

```powershell
python make_short.py --yaml examples/ep01-traders-lose.yaml `
  --voice en-US-ChristopherNeural `
  --bgm ..\assets\bgm\default.mp3 `
  --bgm-volume 0.12 `
  --keep-work
```

---

## 流程图

```
YAML / markdown 脚本
    ↓
edge-tts 逐镜配音 + 字幕时间轴
    ↓
Pillow 文字卡 或 assets/clips B-roll
    ↓
FFmpeg 合成 → 混 BGM → 烧字幕
    ↓
output/*.mp4 + *.json
```

---

## 与 CapCut SOP 的关系

| 步骤 | 脚本 | CapCut |
|------|------|--------|
| 写稿 | 你 / AI 写 YAML | 同 |
| 配音 | edge-tts 自动 | 手动 TTS |
| 画面 | 文字卡 + 可选 clip | 手选素材 |
| 字幕 | 自动 ASS | 手调 |
| 质量 | 工具感、批量快 | 更精细 |

建议：**批量用脚本**，重点片再用 CapCut 精修。

---

## 故障排除

| 问题 | 处理 |
|------|------|
| `ffmpeg not found` | 安装 FFmpeg 并重启终端 |
| 字幕乱码 | 确保脚本 UTF-8；Windows 字体用 Arial |
| 视频无声音 | 检查 edge-tts 网络（需联网） |
| 想换音色 | `--voice en-US-JennyNeural` 等 |

---

## 文件

```
scripts/
├── make_short.py          主程序
├── script_parser.py       YAML / markdown 解析
├── requirements.txt
├── examples/
│   └── ep01-traders-lose.yaml
└── README.md              本文件
```
