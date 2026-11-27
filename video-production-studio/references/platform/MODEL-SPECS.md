# 视频模型规格

**快照：2026-09-26。**正式制作前，以用户提供的当前 schema 核对参数。

图像模型见 [IMAGE-MODEL-SPECS.md](IMAGE-MODEL-SPECS.md)（快照 2026-08-01）；本文件只含视频模型。

本工作室只保留 Seedance 2.5 与 2.0 系列。Seedance 1.5 Pro、独立音频模型目录及其他视频/后期工具已移除（removed）。

| Model（模型） | id（别名） | 时长 | 分辨率 | 模式 | 画幅 | 媒体职责 | 约束 |
|-------|--------------|----------|-------------|-------|---------------|-------------|-------------|
| Seedance 2.0 | seedance_2_0 (video_standard) | 4–15s | 480p, 720p, 1080p, 4k | std, fast | auto, 16:9, 9:16, 4:3, 3:4, 1:1, 21:9 | medias: start_image, end_image, image_references, video_references, audio_references | mode=fast 不可用 1080p/4k |
| Seedance 2.0 Mini | seedance_2_0_mini | 4–15s | 480p, 720p | — | auto, 16:9, 9:16, 4:3, 3:4, 1:1, 21:9 | medias: start_image, end_image, image_references, video_references, audio_references | — |
| Seedance 2.5 | seedance_2_5 | 4–30s | 480p, 720p, 1080p | t2v, omni_reference, video_edit, video_extension | auto, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16 | medias: start_image, end_image, image_references, video_references, audio_references | start_image/end_image 仅限 omni_reference；t2v 不带参考；omni_reference 至少 1 个参考；图像参考 + 首帧 + 尾帧 ≤ 30；全部参考 + 首帧 + 尾帧 ≤ 50 |

各模型完整参数 schema 在 `model-specs.json`（含 2.5 / 2.0 / 2.0 Mini 的 `bitrate_mode` standard/high）。来源：OSideMedia/higgsfield-ai-prompt-skill v3.42.0（MIT），快照 2026-09-26。

## 选型决策树（视频 ＋ 图像速选）

```text
图像（资产 / 关键帧）还是视频？
├── 图像（详见 image-models.md 与 IMAGE-MODEL-SPECS.md）
│   ├── 写实角色设定板 / 复杂排版 / 多语言文字 / 多参考 → GPT Image 2
│   ├── 赛璐璐动画 / 风格化设定板 / 奇幻生物 → 即梦 Seedream 5.0 Pro
│   ├── 快速探索 / 2K 多版本概念迭代 → 即梦 Seedream 5.0 Lite
│   └── 4K 高清纯环境场景定稿 / 强参考一致性 → 即梦 Seedream 4.5
└── 视频（仅 Seedance 2.5 / 2.0）
    ├── 默认：多参考角色/场景/动作/音频或单条最长 30 秒 → Seedance 2.5 omni_reference
    ├── 完全无参考纯文字测试 → Seedance 2.5 t2v
    ├── 修改已有视频片段（物/景/声音/台词）→ Seedance 2.5 video_edit
    ├── 已有视频前向或后向接续 → Seedance 2.5 video_extension
    ├── 需要原生 4K、mode=fast、genre 提示或 2.0 VFX 重绘 → Seedance 2.0
    └── 2.0 低成本草稿（≤720p）→ Seedance 2.0 Mini
```
