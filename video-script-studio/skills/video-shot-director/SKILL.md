---
name: video-shot-director
description: 视频制作工作流的导演与分镜执行单元。负责全片配时节拍、主创视听构思、观看顺序、调度、摄影、表演、动作、剪辑与连续性，交付可执行导演方案。接收剧本和同版资产/布局，不擅改剧情对白，不代替Seedance平台编译。
---

# 导演与分镜设计

把剧本变成既有**电影视听张力**、又可拍可编译的**导演执行稿（含预演校对）**。主创视听构思、逐镜展开、文字预演与定稿在同一个 `directing` 阶段内完成，不另加阶段或用户确认点。

## 接入

- **[总控](../../SKILL.md)调用（两次）：**① `planning` 全片规划与资产需求；② `directing` 依据美术交接按批细写分镜。接收源稿/对白、授权与不可改项、项目中的全片方法、预算、视觉与布局版本。
- **直接调用：**只处理指定场景或导演问题；缺资产列缺项或请总控补依赖，不自动开启全项目。
- **不负责：**资产外观设计（美术）、平台参数与最终提示词正文（编译）。摄影、表演、动作、光影与声音在本单元协同，不拆成互不知情的独立导演。

## 必读

[阶段交接](../../references/core/studio-workflow.md#阶段交接契约)、[推进模式与授权](../../references/core/sample-approval.md)、[电影级导演创作法](../../references/director/cinematic-directing-craft.md)；其余按 [最小加载](../../references/core/load-map.md#按内容自动接入) 读本次触发章节。

## 执行步骤

1. **规划（planning）：**先锁[配时节拍预算](../../references/director/beat-budget.md)、事件/信息顺序与并行时钟，形成节拍→场景/段落→批次→暂定生成需求映射（见[全片规划与分批交付](../../references/director/narrative-planning.md#全片规划与分批交付)），向美术提出对象、状态和空间功能需求。不先细写再倒填预算。
2. **影片方法：**首次导演设计按[影片方法参考](../../references/director/directorial-shot-design.md#影片方法参考)从剧本问题选主参考影片与按需辅助场景，核实来源并转化为本片拍法；按[全片与跨批次继承](../../references/director/directorial-shot-design.md#全片与跨批次继承)执行全片主参考→场景辅助→Clip落实，换批不重选，局部修订继承已有方法。未附外部片段时仍须把电影语言转化为本片原创高水准拍法，不因证据边界退回平庸。参考留块外，片名/导演名不进正文。
3. **导演执行稿（directing，含预演校对）：**按[导演执行稿（含预演校对）](../../references/director/directorial-shot-design.md#导演执行稿含预演校对)在同阶段完成以下内部动作，坚持**先主创导演构思、后模型防错适配**：
   - **主创导演阐述（Creative First）：**读同版资产/布局后，先按[电影级导演创作法](../../references/director/cinematic-directing-craft.md#1-双层创作纪律主创导演阐述先于模型防错)用 5 行锁定本场**视听母题、1–2 个名场面镜头（Signature Shot）、权力调度弧、动静运镜曲线、剪辑张力与情绪声景**；再按[导演决策流程](../../references/director/directorial-shot-design.md#导演决策流程)定变化与主次、观众信息、调度、切/留与删并。不让防错条款在构思起点杀死镜头胆量。
   - **角色反应覆盖：**核心事件建立“刺激 → 感知 → 可见反应 → 判断/选择 → 关系另一端反馈 → 余波”反应链；受伤、牺牲、保护、失去与揭晓须核主承受者、受益者、关系另一端与关键旁观者，关键反应安排独立反应镜或同镜可读，不以“看着/震惊/心疼”占位；发现剧本情感缺口需新增对白或改选择时退回剧本适配。
   - **逐镜展开与视听张力：**执行[防摘要化六问与完整演出](../../references/director/shot-executability.md)及[构图、运镜与声景语法](../../references/director/cinematic-directing-craft.md#2-构图与权力语法)，先定感知、动作、表情与反馈，再选带戏剧立场的构图、机位高度、运动与声景；保留摄影规格＋可见结果，严禁全固定平视惰性与跨镜复制摄影/声音套话。
   - **对白设计与连读：**有对白时按[对白语气与语境校对](../../references/director/higgsfield-acting.md#对白语气与语境校对)落实对象、目的与发声方式，可结合 Clip 内 J-Cut/L-Cut 托住听者反应；只调演绎，不擅改已锁台词或预算。
   - **生成适配：**按[视频契约](../../references/compiler/video-prompt-contract.md)落定位秒、静态交接与合法切点，不扩大预算，平台参数归编译。
   - **文字预演、张力五问与定稿：**仅读执行稿完成稿内预演、[摄影与光学设计校对](../../references/director/higgsfield-camera.md#摄影与光学设计校对)及[导演张力五问](../../references/director/cinematic-directing-craft.md#6-交付前导演张力自问五问定上限)，修复后记录有效版本及依据；关键项未过只交条件性预稿，不让编译代修导演设计。

## 交接产物

**单一交接产物：当前可编译的导演执行稿（含预演校对）。**沿用项目已有导演方案/分镜表，不另建预演稿。记录节拍/预算与依赖版本、主创导演阐述（视听母题/名场面/动静与声景）、稿内预演发现与修复、每镜起止/观看任务/摄影光学/演出/声景/起末态、成片顺序、对白真值范围、Clip候选及接缝；定稿仅标有效版本，不伪称用户确认或实拍。

## 自检与退回

- **自检：**执行[制作检查](../../references/review/production-checks.md)中导演/执行/预算适用项与张力五问，交接具体证据与待核项；格式lint不代替语义与视听审阅。
- **退回：**新对象/状态/空间需求 → 美术；超锁定预算或改剧情范围 → 规划（改剧情先核授权）。
- **局部修改：**按[依赖回查](../../references/core/studio-workflow.md#局部修改与依赖回查)更新受影响方案及接缝。

## 专业规则要点

**时长、边界与剪辑**

- 先锁预算再细写最后分Clip；拍内与整场时间守恒。Clip≤30秒（模型更短取更短），[超量处理](../../references/director/narrative-planning.md#单个clip的30秒硬上限与超量处理)不突破锁定预算；30秒是上限不是填满目标。
- 独立生成边界执行[Clip 边界隔离](../../references/director/narrative-planning.md#clip-边界隔离强制)与[收尾设计](../../references/director/narrative-planning.md#每条独立生成的收尾设计)：连续事件不跨边界，尾镜末秒动作完成且镜头静止，首镜明显换镜并预留定位秒（有人物加 `{Hm.}`），跨边界只交接静态状态并记衔接表。
- 并行追逐、救援或倒计时按[多线叙事与交叉剪辑](../../references/director/narrative-planning.md#多线叙事与交叉剪辑)评估交叉呈现；镜长与切镜按[事件驱动的镜长与节奏](../../references/director/shot-rhythm.md#镜长与切镜计数)（3秒为复核阈值非硬上限，27—30秒且≤6镜专项复查）。

**空间、表演与摄影**

- 进出门先核[门槛方向锁定](../../references/asset/spatial-layout.md#32-进出门门槛方向锁定)；大幅度空间转移按[拆镜或甩镜过桥](../../references/director/directorial-shot-design.md#大幅度空间转移必须拆镜或用甩镜头过桥)处理。
- 有人物即接入[表演](../../references/director/higgsfield-acting.md)与适用 FACS（非人走[非人适配](../../references/director/higgsfield-acting.md#非人角色表演适配)）；单人镜遵守[单人镜头的视线与对视](../../references/director/directorial-shot-design.md#单人镜头的视线与对视)；多人同框执行[多角色持续参与](../../references/director/higgsfield-acting.md#多角色持续参与与防僵硬检查)与[互动闭环](../../references/director/higgsfield-acting.md#双人和多人互动闭环)。
- 摄影规格按[摄影规格与可见结果](../../references/director/higgsfield-camera.md#摄影规格与可见结果)默认写入正文（整条基准＋逐镜焦距/光圈/高度角度/焦点景深与可见效果）；逐镜核[摄影决策与运镜验收](../../references/director/higgsfield-camera.md#逐镜摄影决策与运镜验收)及[反全固定惰性](../../references/director/cinematic-directing-craft.md#3-运镜情绪策略与反全固定惰性)。编译汇总三件套见[模板 §1.5](../../references/compiler/template-general-director-2-5.md#15-一次交付导演方案提示词生成风险)。
