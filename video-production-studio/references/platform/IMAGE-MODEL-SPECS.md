# 图像模型规格

**快照：2026-08-01。**正式制作前，以用户提供的当前 schema 核对参数。

本工作室图像生成仅保留 **GPT Image 2** 与 **即梦 Seedream 系列**（5.0 Pro / 5.0 Lite / 4.5）；其余第三方或旧平台图像模型已移除。

| Model（模型） | id（别名） | 时长 | 分辨率 | 模式 | 画幅 | 媒体职责 | 约束 |
|-------|--------------|----------|-------------|-------|---------------|-------------|-------------|
| GPT Image 2 | gpt_image_2 | — | 1k, 2k, 4k | — | 1:1, 4:3, 3:4, 16:9, 9:16, 3:2, 2:3 | medias: image | 最多 16 张参考；原生支持多语言文字渲染与 O 系列推理构图 |
| Seedream 4.5 | seedream_v4_5 | — | — | — | 1:1, 4:3, 16:9, 3:2, 21:9, 3:4, 9:16, 2:3 | medias: image_references | 即梦（Seedream）：4K 档（`quality` basic/high） |
| Seedream 5.0 Lite | seedream_v5_lite | — | — | — | 1:1, 4:3, 3:4, 16:9, 9:16, 21:9 | medias: image_references | 即梦（Seedream）：2K 快速高性价比档 |
| Seedream 5.0 Pro | seedream_v5_pro | — | 1k, 1.5k, 2k | — | 1:1, 4:3, 3:4, 16:9, 9:16, 3:2, 2:3, 21:9 | medias: image_references | 即梦（Seedream）：1k/1.5k/2k，擅长赛璐璐动画、风格化资产与多格排版 |

各模型完整参数 schema 在 `image-model-specs.json`；即梦 Seedream 专属写作、参考编辑与参数区分见 [即梦 Seedream 实操指南](jimeng-seedream.md)。
