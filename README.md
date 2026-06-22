# 短视频自媒体 · 0 基础起号方案

> 与 `xauusd-analysis` **并列独立** 的个人项目。  
> 目标：**YouTube · TikTok · 抖音** 等平台从 0 到稳定更新，含 **搬运/混剪起号** 与 **原创升级** 双路径。

---

## 5 分钟上手

1. 读 [`00-start-here.md`](./00-start-here.md) — 选路径 A（搬运混剪）或 B（原创）
2. **YouTube Faceless 交易心理号？** → [`niches/faceless-behavior-shorts/`](./niches/faceless-behavior-shorts/) ⭐ NEW
3. 填 [`00-contract.md`](./00-contract.md) — 每周时间、赛道、底线
3. 打开 [`roadmap/phase-0-prep.md`](./roadmap/phase-0-prep.md) — 第 1–2 周准备
4. 按平台读 [`platforms/`](./platforms/) 对应文档并完成账号搭建
5. 用 [`templates/weekly-content-plan.md`](./templates/weekly-content-plan.md) 排本周内容

---

## 适合谁

- **0 基础**：没做过视频、不懂剪辑也能按步骤来
- **想快速验证**：先用搬运/混剪/解说 **低风险试赛道**
- **想长期做**：3 个月内从搬运过渡到 **30%+ 原创**

---

## 仓库导航

```
video-creator-bootcamp/
├── README.md
├── 00-start-here.md              总路线图 + 路径选择
├── 00-contract.md                创作者公约（签字用）
│
├── strategy/                     策略层
│   ├── niche-selection.md        赛道与定位
│   ├── repost-vs-remix.md        搬运 vs 混剪 vs 原创
│   └── platform-comparison.md    平台差异一张表
│
├── platforms/                    分平台手册
│   ├── youtube.md
│   ├── tiktok.md
│   ├── douyin.md
│   └── bilibili-kuaishou.md
│
├── repost/                       搬运/混剪起号（合规向）
│   ├── legal-and-rules.md        版权与平台规则 ⚠ 必读
│   ├── workflow.md               从找素材到发布全流程
│   ├── dedup-transform.md        去重与二次创作
│   └── source-selection.md       素材来源与筛选
│
├── original/                     原创升级
│   ├── zero-to-first-video.md    第一条原创怎么拍
│   ├── script-templates.md       脚本模板
│   └── gear-minimum.md           最低设备清单
│
├── operations/                   运营
│   ├── account-setup.md          多平台账号搭建
│   ├── posting-schedule.md       发布时间与时区
│   ├── title-cover-hooks.md      标题/封面/前 3 秒
│   ├── analytics-basics.md       数据看什么
│   └── monetization.md           变现路径
│
├── roadmap/                      阶段计划
│   ├── phase-0-prep.md           第 1–2 周
│   ├── phase-1-launch.md         第 3–6 周
│   ├── phase-2-grow.md           第 7–12 周
│   └── 90-day-milestones.md      90 天里程碑
│
├── niches/                       ⭐ NEW  垂直赛道方案
│   ├── faceless-behavior-shorts/ YouTube Faceless 交易心理 Shorts 完整方案
│   └── douyin-christian-praise-analysis.md  抖音基督赞歌可行性分析
│
├── scripts/                      ⭐ NEW  自动化 Shorts 出片
│   ├── make_short.py             edge-tts + FFmpeg → 1080×1920 mp4
│   └── README.md                 安装与用法
│
├── assets/                       可选 B-roll / BGM
│   ├── clips/
│   └── bgm/
│
└── templates/
    ├── weekly-content-plan.md
    ├── video-production-checklist.md
    └── repost-log.csv
```

---

## 两条路径（可并行，推荐先 A 后 B）

| | 路径 A · 混剪起号 | 路径 B · 原创 |
|---|------------------|---------------|
| **周期** | 第 1–8 周主力 | 第 9 周起逐步加 |
| **产出** | 解说 / 混剪 / 翻译出海 | 口播 / 实拍 / 教程 |
| **优点** | 上手快、练剪辑与网感 | 版权稳、易变现、粉丝粘 |
| **注意** | 必须 **二次创作**，见 `repost/legal-and-rules.md` | 需稳定脚本与出镜/配音 |

---

## 90 天目标（ realistic）

| 指标 | 目标 |
|------|------|
| 发布条数 | ≥ 60 条（约每周 5 条） |
| 主平台粉丝 | 1 个平台 ≥ 1000（或 10 万播放） |
| 技能 | 会剪映/CapCut 基础 + 标题封面 + 看后台 |
| 结构 | 固定 1 个赛道 + 1 套片头片尾 |

---

## 免责声明

本仓库为 **个人学习与运营笔记**，不构成法律意见。搬运/混剪务必遵守各平台规则与当地版权法；**纯搬运、无改动的盗搬有风险**，文档只推荐 **合规二次创作** 路径。

---

## 版本

| 版本 | 日期 |
|------|------|
| v1.0 | 2026-06-13 | 首版：0 基础起号 + 搬运混剪 + 三平台手册 |
| v1.1 | 2026-06-13 | Faceless 交易心理 YouTube 方案 + 抖音赞歌分析 |
| v1.2 | 2026-06-13 | `scripts/make_short.py` 自动化 Faceless Shorts 出片 |
