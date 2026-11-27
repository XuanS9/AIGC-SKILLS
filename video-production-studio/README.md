# 资产与视频提示词制作工坊（video-production-studio）

单入口双产线制作系统：接收确认剧本或资产/分镜需求，在授权范围内连续产出**美术资产与空间布局**（产线 A）及**导演执行稿与 Seedance 2.5/2.0 视频提示词**（产线 B），并完成质检闭环。

上游剧本开发与叙事导演构思归 Skill **`screenplay-studio`**（参考 `references/04-narrative-direction.md`，可选交接，不要求同级安装）；缺少上游包或 `narrative_direction` 时仍可直接按用户剧本制作。需修改剧情、对白原句或揭示顺序时，按授权剧本修订并回写源稿版本。

## 目录结构

```text
video-production-studio/
  SKILL.md                  # 唯一总入口（路由、双产线主流程与交付规范）
  references/
    core/                   # 流程总控、推进与授权、项目工作区、最小加载
    asset/                  # 产线 A：资产设计依据、总表门槛、画风、空间布局、角色交付规范
    director/               # 产线 B：配时节拍、视听导演创作法、执行稿分镜、表演、摄影、声音、动作
    compiler/               # 产线 B：视频契约、导演编译、跨类型模板与范本、负向约束
    review/                 # 质检与返工：分层验收、复查闭环、控制返工与故障排查
    platform/               # 模型规格：Seedance 2.5（默认）/ 2.0，图像 GPT Image 2 / 即梦 Seedream
  scripts/                  # 自动化契约、预算、资产依据、节奏、总表与覆盖检查工具及单测
```

文本转换链统一为：**剧本 → [导演执行稿（含预演校对）](references/director/directorial-shot-design.md#导演执行稿含预演校对) → 视频提示词**。预演检查、修复与定稿均在 `directing` 内完成，不新增独立阶段或审批。

## 使用方式

- **完整制作（默认连续推进）**：「这是确认剧本，请完成资产、分镜与视频提示词制作，按授权连续推进。」
- **逐阶段确认**：「先给样本，每阶段等我确认后再展开。」
- **单条快速 / 轻量试片**：「用单条快速模式写一条 15 秒片段提示词。」
- **局部修改 / 单项任务**：「修改第 1-2 条运镜并复查接缝」或「只新建角色 @XX 的资产设定图提示词」。

## 核心规则入口

- [总入口](SKILL.md)
- [单条快速速查卡](references/core/quick-single-clip.md)
- [工作流与阶段交接](references/core/studio-workflow.md)
- [推进模式与授权](references/core/sample-approval.md)
- [最小加载与规则归属](references/core/load-map.md)
- [项目工作区与当前文件归档纪律](references/core/project-workspace.md#当前文件与归档纪律)
- [多季多集共享与独立文件规则](references/core/project-workspace.md#多季多集共享与独立文件)
- [视频提示词契约与默认值](references/compiler/video-prompt-contract.md)
- [制作检查与本地工具](references/review/production-checks.md)

## 本地检查

包根目录运行：

```bash
python3 scripts/studio_check.py --file /path/to/video.txt --model seedance_2_5 --asset-registry /path/to/project/asset-registry.json
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
```
