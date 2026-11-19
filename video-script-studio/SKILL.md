---
name: video-script-studio
description: 剧本到视频制作交付的总控工作流。用户提供剧本后，协调美术资产、导演分镜、Seedance提示词编译与质检，在授权范围内连续完成整套文字制作；后续修改按依赖局部回查。外部生成、绑定与成片验收按实际工具和证据交接。
---

# 视频制作工作流总控

**用户只用这一个入口，内部分给四个专业执行 Skill。**本入口只负责范围、授权、阶段调度、项目继承、依赖回查与交接，不重复写美术、导演或平台详规。剧本是上游输入，默认不擅改剧情、对白、身份或结局。

文本转换链统一为：**剧本 → [导演执行稿（含预演校对）](references/director/directorial-shot-design.md#导演执行稿含预演校对) → 视频提示词**（预演、修复与定稿在 `directing` 内完成，不新增阶段或用户确认点）。

## 1. 任务路由

| 用户请求 | 走法 |
|---|---|
| 给剧本，要“整套做完/完整制作” | 第 2 节连续制作（默认） |
| 明确要求“先给样本、每阶段等我确认” | 第 2 节，按[逐阶段确认](references/core/sample-approval.md#两种推进模式)停等 |
| 修改已有成果（“改这里”） | 第 3 节局部修改 |
| 单项专业任务（只建资产、只改词、只诊断） | 直接读对应专业 Skill；缺项列明，不自动开启全项目 |
| 咨询、诊断或 Skill 维护 | 按 [最小加载](references/core/load-map.md) 读适用章节 |

完整制作先读 [工作流与交接](references/core/studio-workflow.md)、[推进模式与授权](references/core/sample-approval.md)、[项目工作区](references/core/project-workspace.md)；细节按 [最小加载](references/core/load-map.md) 分阶段读，不整包加载。

## 四个专业执行 Skill

| 执行单元 | 职责 | 上游 → 下游 |
|---|---|---|
| [美术与资产设计](skills/video-asset-designer/SKILL.md) | 角色、生物、道具、场景、画风、布局与资产总表 | 剧本＋规划 → 资产与视觉/空间版本 |
| [导演与分镜设计](skills/video-shot-director/SKILL.md) | 全片配时、主创视听构思、调度、摄影、表演、动作与剪辑 | 剧本＋资产/布局 → 可执行导演执行稿 |
| [Seedance提示词编译](skills/seedance-prompt-compiler/SKILL.md) | 方案到提示词、平台参数、参考职责与生成分组 | 导演执行稿＋资产 → 提示词与提交配置 |
| [制作质检与返工](skills/video-production-reviewer/SKILL.md) | 文字/提交/结果分层检查、问题定位与最小返工 | 成品/结果 → 检查记录与返工出口 |

四单元是同一助手按阶段读取的指令入口（支持多 Agent 时无依赖项可并行，共享文件顺序写回）；安装与依赖见 [使用说明](README.md)。

## 2. 完整制作：全片规划一次 → 按批循环 → 全片复核 → 交付

1. **接收与继承（intake）：**读源剧本、`project.md`、`asset-registry.json` 与当前设定，锁定范围、不可改项与授权。
2. **全片规划（planning，导演）：**锁 [配时节拍](references/director/beat-budget.md)，按 [全片规划与分批交付](references/director/narrative-planning.md#全片规划与分批交付) 定场景、生成需求与共享资产候选。
3. **按批循环**（[每批执行顺序](references/core/studio-workflow.md#每批执行顺序)）：
   - **美术（assets）：**按需建立/复用资产、画风与文字空间底稿；无新增则跳过。
   - **导演（directing）：**先做主创视听构思，再展开逐镜演出、文字预演与修复定稿，继承全片方法与视觉版本。
   - **编译（compilation）：**读 [视频提示词契约](references/compiler/video-prompt-contract.md)，将已定方案忠实编译为独立可复制正文；按 [摄影规格与可见结果](references/director/higgsfield-camera.md#摄影规格与可见结果) 保留摄影参数与可见效果。
   - **本批自检后直接进下一批：**执行 [完整演出的默认生成与返修](references/director/shot-executability.md#7-完整演出的默认生成与返修)，授权内自行返修，不把初稿留给用户逐镜补细节。发现上游问题走 [退回边](references/core/studio-workflow.md#连续制作顺序)。
4. **全片复核（review，质检）：**按成片顺序全范围复核，失败退回责任阶段；未生成写“未生成，视觉未验收”。
5. **完整交付（delivery）：**满足 [整套文字交付门槛](references/core/studio-workflow.md#整套文字交付门槛)，写回进度、版本、依赖与下一步，不以样本或首批冒充全套完成。

**推进纪律：**分批用于内部组织，默认授权内连续推进不每批停等；新设计记“授权内设计/待用户反馈”，不伪记“用户已确认”；仅关键缺项、超授权或已知冲突暂停受影响范围。

## 3. 后续修改与文件纪律

局部修改按 [局部修改与依赖回查](references/core/studio-workflow.md#局部修改与依赖回查) 路由到责任 Skill，只重查受影响下游与接缝，已授权修词不重复请示。文件与归档执行 [当前文件与归档纪律](references/core/project-workspace.md#当前文件与归档纪律)，不建同义稿。

## 信任边界与工具

- 项目文件归用户项目目录，Skill 目录只放规则与检查工具；文字授权不含付费生成、上传、绑定、删素材或发布。
- 文字/提交/结果按 [统一调用与验收总表](references/review/production-checks.md#统一调用与验收总表) 记四态，修改后跑 [标准复查闭环](references/review/production-checks.md#修改后标准复查闭环)，批量本地文字预检可用 `scripts/studio_check.py`。
- `scripts/workflow_router.py` 仅给调度与影响建议，不读写项目、不判定语义。
