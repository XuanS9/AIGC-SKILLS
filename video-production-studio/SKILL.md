---
name: video-production-studio
description: 接收确认剧本或资产/分镜需求，在授权范围内连续产出美术资产、空间布局、导演执行稿与 Seedance 2.5/2.0 视频提示词，并完成质检闭环；图像支持 GPT Image 2 与即梦 Seedream。
---

# 资产与视频提示词制作工坊

将确认剧本转为**美术资产/布局**与**导演执行稿/Seedance 2.5/2.0 视频提示词**，授权内连续推进。

- **上游边界**：剧本、对白与叙事构思归 **`screenplay-studio`**（可选交接，缺包不阻塞）；默认不擅改剧情、对白或揭示顺序。
- **文本转换链**：**剧本 → [导演执行稿（含预演校对）](references/director/directorial-shot-design.md#导演执行稿含预演校对) → 视频提示词**（预演修复与定稿在导演内完成，不增阶段审批）。

## 1. 任务路由

| 请求 | 走法 |
|---|---|
| 整套/按批制作（默认） | **内部两步隔离自动推进**：先成《导演蓝图》自审修零 → 锁死后再编译提示词（不停等） |
| 先给样本/分阶段确认 | 按[推进模式](references/core/sample-approval.md)停等确认后再展开 |
| 单条 Clip / 轻量试片（≤30秒） | 读[速查卡](references/core/quick-single-clip.md)＋[契约](references/compiler/video-prompt-contract.md)，跑 `studio_check.py` |
| 仅资产/分镜/提示词或局部修改 | 按[最小加载](references/core/load-map.md)读对应产线与[局部回查](references/core/studio-workflow.md#局部修改与依赖回查) |
| 重写剧情、对白或揭示顺序 | 回 **`screenplay-studio`** 授权修订并回写后继续 |

完整制作先读[说明](README.md)、[工作流](references/core/studio-workflow.md)、[推进模式](references/core/sample-approval.md)、[工作区](references/core/project-workspace.md)与[最小加载](references/core/load-map.md)，不整包预读。

## 2. 主流程：全片规划 → 按批双产线 → 复核交付

1. **接收与规划（intake → planning）**：读源稿、人物档案、`project.md` 与 `asset-registry.json`；锁[配时节拍](references/director/beat-budget.md)，按[全片规划与分批交付](references/director/narrative-planning.md#全片规划与分批交付)定场景、批次、成片顺序与共享资产候选，无新增资产则跳过资产步骤。
2. **产线 A · 资产与空间设计**：
   - 按[资产建立门槛](references/asset/asset-registry.md#资产建立门槛按独立视频提示词计数)筛共享对象（≥2 独立提示词须建资产），维护同一总表；走[剧本到设计的最小闭环](references/asset/asset-design-basis.md#剧本到设计的最小闭环)与[造型辨识度与身材设计](references/asset/asset-design-basis.md#造型辨识度与身材设计)。
   - 角色按[角色资产交付规范](references/asset/template-character-asset-delivery.md)与[高辨识度角色设计](references/asset/iconic-character-design.md)（生物无波形）；场景守[场景资产内容边界](references/asset/spatial-layout.md#场景资产内容边界)、[门槛方向](references/asset/spatial-layout.md#32-进出门门槛方向锁定)与[场景构图](references/asset/cinematic-scene-design.md)；生图仅用 GPT Image 2 / 即梦 Seedream。
   - 画风执行[资产图先定画风与细节](references/asset/higgsfield-style.md#资产图先定画风与细节)、[全片风格短句](references/asset/higgsfield-style.md#全片风格短句)与[跨Clip画风与明暗连续性](references/asset/higgsfield-style.md#跨clip画风与明暗连续性)。**只检本轮新建或修改的资产**。
3. **产线 B · 导演分镜与 Seedance 编译**：
   - **叙事兑现与问题分流：**核既定变化、信息顺序与反流程注水；执行缺陷本地修，源稿问题交授权剧本修订并回写版本。
   - **视听执行阐述：**按[导演宪章](references/director/directorial-shot-design.md#导演决策流程)（`L1 物理与人性 > L2 先锁逐镜景别骨架：外扩牺牲全景、内爆暗涌特写 > L3 观片流 > L4 防错不反噬`）、[电影级导演创作法](references/director/cinematic-directing-craft.md)（戏剧含金量与反流程注水）、[影片参考](references/director/directorial-shot-design.md#影片方法参考)及[跨批继承](references/director/directorial-shot-design.md#全片与跨批次继承)定景别与声景。
   - **逐镜展开与边界：**锁[实体状态机](references/director/directorial-shot-design.md#实体状态机先锁状态与能力边界再排分镜与编译)，落实[摄影规格](references/director/higgsfield-camera.md#摄影规格与可见结果)、[光学校对](references/director/higgsfield-camera.md#摄影与光学设计校对)、[单人视线](references/director/directorial-shot-design.md#单人镜头的视线与对视)、[多角色参与](references/director/higgsfield-acting.md#多角色持续参与与防僵硬检查)、[互动闭环](references/director/higgsfield-acting.md#双人和多人互动闭环)、[Clip 边界](references/director/narrative-planning.md#clip-边界隔离强制)、[30秒上限](references/director/narrative-planning.md#单个clip的30秒硬上限与超量处理)与[多线叙事](references/director/narrative-planning.md#多线叙事与交叉剪辑)，在 `directing` 预演定稿。
   - **生成适配与编译：**先核导演执行稿有效版本，按[视频契约](references/compiler/video-prompt-contract.md)、[固定资产入口](references/compiler/template-general-director-2-5.md#固定资产入口)、[块结构](references/compiler/template-general-director-2-5.md#1-块结构higgsfield--dreamina-seedance-25-标准)与[一次交付](references/compiler/template-general-director-2-5.md#15-一次交付导演方案提示词生成风险)忠实编译 Seedance 2.5/2.0，保留摄影参数与可见效果。
4. **质检复核与交付（review → delivery）**：
   - 抽检流程注水（区分源稿问题与执行新增；需改故事走授权剧本修订并回写版本），跑 `scripts/studio_check.py`，按[统一调用与验收总表](references/review/production-checks.md#统一调用与验收总表)与[修改后标准复查闭环](references/review/production-checks.md#修改后标准复查闭环)做独立红队审片记四态，达[交付门槛](references/core/studio-workflow.md#整套文字交付门槛)后以验收卡交付。
   - 文件归档与多季多集执行[当前文件与归档纪律](references/core/project-workspace.md#当前文件与归档纪律)与[多季多集共享规则](references/core/project-workspace.md#多季多集共享与独立文件)。

## 3. 边界

产物归用户项目目录；文字授权不含付费生成、上传、绑定或发布，未生成记“未生成，视觉未验收”。
