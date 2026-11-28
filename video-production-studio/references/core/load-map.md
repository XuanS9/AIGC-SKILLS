# 最小加载与规则归属

本页是任务路由与读取范围的唯一维护点。主入口负责总控与推进纪律，下表负责按任务与内容触发最小读取范围，其他模块只引用、不再维护平行阅读表。按任务读取章节指完整读取该章节（截断时按 offset 续读），不以 grep 命中代替已读。

## 叙事上游定位

叙事导演归 Skill **`screenplay-studio`**（参考 `references/04-narrative-direction.md`，信息性定位，不要求同级安装）。本包继承已定场景功能、信息/揭示顺序、人物选择、行动/反应含义、**主力角色五维鲜活锚（视觉外号/标志行为/语言指纹/性格反差/情绪开关）**、**全集情绪波形（起承转合 × 1–5 档）**、**Setpiece Map** 及概念视听意图；`narrative_direction` 为可选内容，缺少它或上游包不阻塞直接剧本输入。单纯技术与执行构思在本地解决；改变剧情、对白或揭示顺序走授权剧本修订及增量回写。

## 按阶段读取起点

| 当前阶段 / 任务 | 最小读取起点 |
|---|---|
| 单条快速创作 / 轻量试片（≤30秒单Clip） | [单条快速速查卡](quick-single-clip.md)、[视频契约](../compiler/video-prompt-contract.md) |
| 制作调度、恢复、修改影响与全范围交付 | [主入口](../../SKILL.md)、[工作流与交接](studio-workflow.md)、[推进模式与授权](sample-approval.md)、[项目工作区](project-workspace.md) |
| 产线 A · 资产 / 画风 / 空间布局设计 | [资产依据](../asset/asset-design-basis.md)、[高辨识度角色设计](../asset/iconic-character-design.md)、[资产总表](../asset/asset-registry.md)、[空间布局](../asset/spatial-layout.md)、[场景概念构图](../asset/cinematic-scene-design.md)、[风格](../asset/higgsfield-style.md)、[角色交付规范](../asset/template-character-asset-delivery.md) |
| 产线 B · 规划、节拍、分镜、摄影/表演/动作 | [配时节拍](../director/beat-budget.md)、[叙事规划](../director/narrative-planning.md)、[导演分镜](../director/directorial-shot-design.md)、[电影级导演创作法](../director/cinematic-directing-craft.md)、[镜长节奏](../director/shot-rhythm.md) |
| 产线 B · Seedance 提示词编译与模型参数 | [视频契约](../compiler/video-prompt-contract.md)、[导演编译](../compiler/director-compiler.md)、[跨类型导演模板](../compiler/template-general-director-2-5.md)、[Seedance 2.5](../platform/seedance-2-5/higgsfield-seedance-2-5.md) |
| 质检复核、结果诊断与最小返工 | [制作检查](../review/production-checks.md)、[控制与返工](../review/director-control-retake.md)、[故障排查](../review/higgsfield-troubleshoot.md) |

## 读取纪律

1. **首次完整视频创作 / 完整改写**：只读各文件页首“本页导航｜首次完整视频必读”列出的章节：[视频契约](../compiler/video-prompt-contract.md)（全文）、[编译模板](../compiler/template-general-director-2-5.md)、[导演编译](../compiler/director-compiler.md)、[叙事规划](../director/narrative-planning.md)、[导演分镜](../director/directorial-shot-design.md)、[电影级导演创作法](../director/cinematic-directing-craft.md)、有人物时[表演](../director/higgsfield-acting.md)（含[眼神生命力](../director/higgsfield-acting.md#眼神生命力eye-life)）、含人脸近景/特写时[FACS 物理微节拍与情绪配方](../director/higgsfield-facs.md#物理微节拍脸以外的身体physical-micro-beats--the-body-beyond-the-face)＋[情绪 8 通道与微表情词汇](../director/vocab.md#情绪作为可见行为通道emotion-as-visible-behavior--channels)与[完整演出范本](../compiler/template-full-performance-example.md)。其余按下方触发加载，选定章节完整读取。
2. **单条快速创作 / 轻量试片**：≤30 秒独立 Clip 优先读[单条快速速查卡](quick-single-clip.md)＋[视频契约](../compiler/video-prompt-contract.md)；命中多批、共享资产、多线交叉、复杂群戏/打斗或整场节拍预算时，立即升级完整流程。
3. **已授权局部修词/修错**：读当前契约、受影响条目与接缝、对应规则及复查闭环；未变内容复用原证据，不重加载全库。
4. **非人与专项**：非人角色只读[非人适配](../director/higgsfield-acting.md#非人角色表演适配)与通用行为；纯景观、产品或咨询不强套人物/故事模板。
5. **模型默认**：视频默认 **Seedance 2.5**（读 [2.5 指南](../platform/seedance-2-5/higgsfield-seedance-2-5.md) 的速查、共享叙事规划、模式路由、参数面、核心公式、参考职责、多参考五步、长视频阶段、括号语法、硬限制与提交前检查）；**Seedance 2.0** 仅在用户指定、需要原生 4K/`mode=fast`/`genre` 或对应诊断时加载。图像模型仅读 [图像模型参考](../platform/image-models.md) 中 **GPT Image 2** 与 **即梦 Seedream** 适用条目。
6. **落点**：实际读取、正文落点与四态结论记入 `project.md`/总表（无工作区置块外）；减少冗余预读不免除任何规则落实或语义审阅。

## 按内容自动接入

**按内容自动接入**（唯一触发表：命中下列情境即读取对应模块，交付前在调用记录与正文中落实相应**证据**）：

- 多季多集规划、续写新集、跨集复用资产或共享设定修改：读[多季多集：共享与独立文件](project-workspace.md#多季多集共享与独立文件)和[资产总表](../asset/asset-registry.md#多季多集的登记范围)。**证据：**完整季集身份、共享来源与采用版本、本集受控引用、前集承接及改动实际影响集数与复核范围。
- 任何视频提示词（含单条、无对白及改写）：读[叙事规划](../director/narrative-planning.md)、[电影级导演创作法](../director/cinematic-directing-craft.md)、[导演决策流程](../director/directorial-shot-design.md#导演决策流程)、[导演执行稿（含预演校对）](../director/directorial-shot-design.md#导演执行稿含预演校对)（含[实体状态机](../director/directorial-shot-design.md#实体状态机先锁状态与能力边界再排分镜与编译)）、[导演编译](../compiler/director-compiler.md)、[跨类型导演模板](../compiler/template-general-director-2-5.md)、[摄影规格与可见结果](../director/higgsfield-camera.md#摄影规格与可见结果)；完整创作/改写另读[完整演出范本](../compiler/template-full-performance-example.md)。**证据：**写正文前的当前执行稿、关键实体状态机（当前态/能力边界/跃迁链）与依赖版本、已定意图的兑现、未定处的原创视听执行阐述、稿内预演发现与修复、逐 Clip 时轴与正文映射。
- 导演张力诊断（“拍得平、全固定、缺电影感/名场面/情绪托不起来”或流程注水疑点）：完整读[电影级导演创作法](../director/cinematic-directing-craft.md)（含[名场面分层与四拍工艺](../director/cinematic-directing-craft.md#35-名场面分层与四拍工艺)与[特写微表情、配角共鸣箱与情绪蓄压](../director/cinematic-directing-craft.md#45-特写微表情配角共鸣箱与情绪蓄压)，对照范例按需读[强导演实战对照库](../director/cinematic-directing-craft-examples.md)），核叙事意图与画面/声音落差，修心理运镜、构图与破格白名单、机位、调度、动静、Eye-Trace 与 Clip 内 J-Cut/L-Cut、名场面四拍/光色峰值/Hero Keyframe 拆解、特写三拍微表情折返、配角情绪共鸣箱及 VO/OS 与具体声景，并按[导演执行稿](../director/directorial-shot-design.md)区分执行拖长与源稿问题（需改叙事走授权剧本修订）。**证据：**源稿/叙事交接版本、Setpiece Map 倾斜与执行修复落点、特写微表情/配角托举与后期声乐预留引文。
- 整场/整批重编、紧急戏或“太慢/操作教程”诊断：完整读[配时节拍](../director/beat-budget.md)，锁成片预算与并行时钟后再细写；适用完整剧情运行 `beat_budget_lint.py`。**证据：**已锁预算与实际镜段映射，对账结果；删并涉及源稿则记授权与回写版本。
- 全片规划、分批展开、续批或跨批接缝：读[全片规划与分批交付](../director/narrative-planning.md#全片规划与分批交付)、[全片与跨批次继承](../director/directorial-shot-design.md#全片与跨批次继承)和[项目工作区](project-workspace.md)。**证据：**节拍→场景→批次→Clip 映射、全片/本场方法版本、成片相邻接缝、最终按成片顺序通读；换批不重选影片，未写后批不追认通过。
- 首次导演执行或需要影片执行参考：读[影片方法参考](../director/directorial-shot-design.md#影片方法参考)，继承上游 `screenplay-studio` 已用影片与边界，或针对执行难题补查参考/原创拍法。**证据：**已定意图的执行落点；采用参考时记来源、职责、核验状态、方法转化与不采用项。
- 运镜、摄影光学与景深焦点设计/诊断（含 FPV、主观 POV、极端/高冲击视角与特殊运镜预设）：先定观看任务，读[逐镜摄影决策与运镜验收](../director/higgsfield-camera.md#逐镜摄影决策与运镜验收)、[焦段的情绪心理学](../director/higgsfield-camera.md#焦段的情绪心理学)、[高冲击视角与动力学机位工具箱](../director/higgsfield-camera.md#高冲击视角与动力学机位工具箱)、[摄影规格与可见结果](../director/higgsfield-camera.md#摄影规格与可见结果)及[摄影与光学设计校对](../director/higgsfield-camera.md#摄影与光学设计校对)；涉及 FPV/主观/车载/穿物/子弹时间等具名预设或 `@Video` 运镜迁移时另读[运镜词典与视频参考库](../director/higgsfield-camera-catalog.md)（静帧构图另读[图像景别与构图](../platform/higgsfield-image-shots.md)）。**证据：**观看目的、焦段心理依据、固定/运动或高冲击视角触发依据与四要素、每条 `[镜头]` 摄影机/画幅/镜头基准、每真实镜头起始 `摄影：` 焦距及等效基准、光圈、拍摄高度/角度、焦点与景深效果。
- 完整视频防摘要化与镜长节奏复核：完整读[逐镜可执行性与防摘要化](../director/shot-executability.md)及[事件驱动的镜长与节奏](../director/shot-rhythm.md)。**证据：**六问落实到现有字段、拍摄/生成负荷/剪辑因果三轮语义检查发现与修复、超 3 秒及低镜数（27–30 秒≤6 镜）专项复查依据。
- 提示词新写、改写或含糊/冲突诊断：读[导演编译 · 提示词工程速查](../compiler/director-compiler.md#7-提示词工程速查mcsla泛情绪拆解与单变量排障)，术语不确定查[摄影词汇](../director/vocab.md)。**证据：**原问题、采用规则与正文落点（完整视频守导演模板，不套短格式字数上限）。
- 生成失败、漂移或约束冲突：读[控制与返工](../review/director-control-retake.md)（含§6实测返修速查与§7实图回填）、[故障排查](../review/higgsfield-troubleshoot.md)、[共享约束](../compiler/negative-constraints.md)及所选模型失败模块（撰写时只按已识别风险选防偏离项，不粘整表）。**证据：**当前结果、时段、期望与实际差异、最小修复及复验。
- 人物/非人表演、单人视线、多人互动与对白演绎：读[表演](../director/higgsfield-acting.md)（含[非人适配](../director/higgsfield-acting.md#非人角色表演适配)、[多角色持续参与与防僵硬检查](../director/higgsfield-acting.md#多角色持续参与与防僵硬检查)、[互动闭环](../director/higgsfield-acting.md#双人和多人互动闭环)、[对白语气与语境校对](../director/higgsfield-acting.md#对白语气与语境校对)）、[FACS 肌肉控制](../director/higgsfield-facs.md)、[三人演出小样](../director/template-ensemble-reaction.md)及[单人镜头的视线与对视](../director/directorial-shot-design.md#单人镜头的视线与对视)。**证据：**刺激—感知—可见反应—余态—主体接续；逐人/群演持续任务（遮住主角可读）；单人镜头写明画面左右及高低视线落点、不写“与画外 X 对视”。
- 多场景 HTML 分镜表（冷门可选，主流程默认走块结构）与声景：按需读[分镜表导演](../director/higgsfield-shotlist-director.md)与[音频与声景](../director/higgsfield-audio.md)。**证据：**说话人、原句、声源、语境、可听指令与相邻句演绎一致性。
- 进出门、空间调度、跨镜持物与跨 Clip 接缝/多线剪辑：读[空间布局](../asset/spatial-layout.md)（含[门槛方向锁定](../asset/spatial-layout.md#32-进出门门槛方向锁定)与[矢量通道与三维几何无冲突](../asset/spatial-layout.md#33-矢量通道与三维几何无冲突先解几何再选机位)）、[独立生成与同场切镜](../director/narrative-planning.md#独立生成与同场切镜)、[动作同步、接缝去重与整场节奏](../director/narrative-planning.md#动作同步接缝去重与整场节奏)、[多线叙事与交叉剪辑](../director/narrative-planning.md#多线叙事与交叉剪辑)与[生成分组验收](../director/narrative-planning.md#生成分组与短段例外验收)。**证据：**具名门起始→目标侧、方向性矢量（视线/射界/喷吐/路径）的三维无碰撞站位与高差、同版地标与左右持物、前尾后首不重演、多线知情与切离期间推进、短段与合并依据；结构 lint 不判定可剪接性。
- 动作、打斗与追逐（按类型分流，不全包一起读）：先读[动作导演](../director/fight-director.md)（按页首导航跳读）与[动作摄影指南](../director/fight-camera-guide.md)；再按场景**仅加读命中分支**——① **写实格斗、冷兵器/软兵器锁链、地面/水下缠斗或人兽写实近战**：读[写实武术指导](../director/fight-choreography.md)（范本按需读[写实近战演出范本](../compiler/template-melee-example.md)，不读奇幻范本）；② **奇幻法术/远程能量群战**：范本按需读[动作演出范本](../compiler/template-action-example.md)（不读写实武指与近战范本）；③ **需选七类结构骨架或极速密度示例**：按需读[动作设计参考](../director/fight-fight-design.md)；④ **仅打斗审片验收或生成崩坏返修**：按需读[动作诊断](../review/fight-diagnostics.md)。**证据：**实际加载分支、准备/接触/响应/位移与环境残留同一事件时间内成立（写实近战另核轮廓分离、兵器数量与软兵器张力锚点）。
- 资产建立门槛、从故事推导造型、角色组板、辨识度诊断（“没特点/像路人/撞脸撞衫”）与跨 Clip 画风连续性：读[资产总表](../asset/asset-registry.md#资产建立门槛按独立视频提示词计数)、[剧本到设计的最小闭环](../asset/asset-design-basis.md#剧本到设计的最小闭环)（含原文六线索与感官转视觉扫描）、[造型辨识度与身材设计](../asset/asset-design-basis.md#造型辨识度与身材设计)、[人物形象设计](../asset/asset-design-basis.md#人物形象设计身份性格与记忆点)、[高辨识度角色设计法](../asset/iconic-character-design.md)（含分化词库与血亲遗传边界）、[剧本驱动资产小样](../asset/template-story-driven-assets.md)、[角色资产交付规范](../asset/template-character-asset-delivery.md)及[跨Clip画风与明暗连续性](../asset/higgsfield-style.md#跨clip画风与明暗连续性)（导演视觉转译与实拍布光防假按需读[视觉风格词典与配方库](../asset/higgsfield-style-catalog.md#画风原型防跑偏与导演视觉转译)）。**证据：**独立提示词去重计数与共享/单次区分；三秒视觉外号、群像错位矩阵（≥2角色）、破平均脸锚点、涂黑剪影大轮廓、60/30/10 色块与设定外化落点；六行四格（仅面部格完整头部、人类必备声纹/生物不加波形）；同版全片风格短句、世界光源与本场受光；未生成标视觉未验收。
- 场景资产新建、改写或诊断“太复杂/太碎/不够宏伟大气/糊黑”：完整读[电影级场景概念与宏伟构图法](../asset/cinematic-scene-design.md)与[空间布局](../asset/spatial-layout.md)。**证据：**地图（`layout`）与单张画面分家说明、1 主体＋2–3 大结构与留白、机位与地平线、纯环境固定尺度锚、三层景深与大剪影、无不可见暗道/未来时序/密集否定污染。
- 专项实战场景（9:16 竖屏短剧、二维/水墨/风格化 3D、战损/换装多状态衍生、载具/机甲外 `P` 内 `S`、群演阵营表、闪回/梦境、变速/蒙太奇、画内屏幕/信件/HUD/分屏或跨 Clip J/L-Cut）：读[专项实战场景速查卡](../director/production-special-scenarios.md)。**证据：**对应专项规则落点（安全区/非光学段头/i2i 衍生句柄/时空锚点/三阶图文降级或后期声桥备注）。
- 模型选型、规格核对与平台专用语法：读[视频规格与选型](../platform/MODEL-SPECS.md)、[图像规格](../platform/IMAGE-MODEL-SPECS.md)、[图像模型参考](../platform/image-models.md)、[即梦 Seedream 实操指南](../platform/jimeng-seedream.md)、[模型规格维护](../platform/model-spec-maintenance.md)及对应 Seedance 2.5 / 2.0 或 GPT Image 2 文档。**证据：**版本/来源、输入职责、真实绑定与模式限制。

## 详规唯一归属

| 内容 | 负责模块 |
|---|---|
| 总控调度、交接与局部回查 | [主入口](../../SKILL.md)与[工作流](studio-workflow.md) |
| 单条快速模式与轻量试片规则 | [quick-single-clip](quick-single-clip.md) |
| 推进模式、授权与阶段样本 | [sample-approval](sample-approval.md) |
| 跨会话项目记录、归档与多季多集分层 | [project-workspace](project-workspace.md) |
| 视频契约与模型默认值 | [video-prompt-contract](../compiler/video-prompt-contract.md)与[跨类型模板](../compiler/template-general-director-2-5.md) |
| 叙事创作与概念叙事导演 | 上游 Skill `screenplay-studio`（`references/04-narrative-direction.md`） |
| 配时节拍、预算与时间守恒 | [beat-budget](../director/beat-budget.md) |
| 视听导演创作法、执行稿预演、分镜、可执行性与镜长节奏 | [cinematic-directing-craft](../director/cinematic-directing-craft.md)、[directorial-shot-design](../director/directorial-shot-design.md)、[shot-executability](../director/shot-executability.md)、[shot-rhythm](../director/shot-rhythm.md) |
| 摄影规格、运镜、表演与互动 | [higgsfield-camera](../director/higgsfield-camera.md)、[higgsfield-acting](../director/higgsfield-acting.md) |
| 动作导演、写实武指编舞、动作摄影与打斗诊断 | [fight-director](../director/fight-director.md)、[fight-choreography](../director/fight-choreography.md)、[fight-camera-guide](../director/fight-camera-guide.md)、[fight-diagnostics](../review/fight-diagnostics.md) |
| 资产门槛、设计依据、高辨识角色、空间布局、场景构图与画风连续性 | [asset-registry](../asset/asset-registry.md)、[asset-design-basis](../asset/asset-design-basis.md)、[iconic-character-design](../asset/iconic-character-design.md)、[spatial-layout](../asset/spatial-layout.md)、[cinematic-scene-design](../asset/cinematic-scene-design.md)、[higgsfield-style](../asset/higgsfield-style.md) |
| 三层验收、复查闭环与检查工具 | [production-checks](../review/production-checks.md) |

## 文件索引（按目录，按需读取）

| 目录 | 文件 |
|---|---|
| `core/` | [load-map](load-map.md)、[project-workspace](project-workspace.md)、[quick-single-clip](quick-single-clip.md)、[sample-approval](sample-approval.md)、[studio-workflow](studio-workflow.md) |
| `asset/` | [asset-design-basis](../asset/asset-design-basis.md)、[asset-registry](../asset/asset-registry.md)、[cinematic-scene-design](../asset/cinematic-scene-design.md)、[higgsfield-style-catalog](../asset/higgsfield-style-catalog.md)、[higgsfield-style](../asset/higgsfield-style.md)、[iconic-character-design](../asset/iconic-character-design.md)、[spatial-layout](../asset/spatial-layout.md)、[template-character-asset-delivery](../asset/template-character-asset-delivery.md)、[template-story-driven-assets](../asset/template-story-driven-assets.md) |
| `director/` | [beat-budget](../director/beat-budget.md)、[cinematic-directing-craft-examples](../director/cinematic-directing-craft-examples.md)、[cinematic-directing-craft](../director/cinematic-directing-craft.md)、[directorial-shot-design](../director/directorial-shot-design.md)、[fight-camera-guide](../director/fight-camera-guide.md)、[fight-choreography](../director/fight-choreography.md)、[fight-director](../director/fight-director.md)、[fight-fight-design](../director/fight-fight-design.md)、[higgsfield-acting-examples](../director/higgsfield-acting-examples.md)、[higgsfield-acting](../director/higgsfield-acting.md)、[higgsfield-audio-reference](../director/higgsfield-audio-reference.md)、[higgsfield-audio](../director/higgsfield-audio.md)、[higgsfield-camera-catalog](../director/higgsfield-camera-catalog.md)、[higgsfield-camera](../director/higgsfield-camera.md)、[higgsfield-facs](../director/higgsfield-facs.md)、[higgsfield-shotlist-director-historical-calibration](../director/higgsfield-shotlist-director-historical-calibration.md)、[higgsfield-shotlist-director](../director/higgsfield-shotlist-director.md)、[narrative-planning](../director/narrative-planning.md)、[production-special-scenarios](../director/production-special-scenarios.md)、[shot-executability](../director/shot-executability.md)、[shot-rhythm](../director/shot-rhythm.md)、[template-ensemble-reaction](../director/template-ensemble-reaction.md)、[vocab](../director/vocab.md) |
| `compiler/` | [director-compiler](../compiler/director-compiler.md)、[negative-constraints](../compiler/negative-constraints.md)、[seedance-bilingual-json](../compiler/seedance-bilingual-json.md)、[template-action-example](../compiler/template-action-example.md)、[template-full-performance-example](../compiler/template-full-performance-example.md)、[template-general-director-2-5-examples](../compiler/template-general-director-2-5-examples.md)、[template-general-director-2-5](../compiler/template-general-director-2-5.md)、[template-melee-example](../compiler/template-melee-example.md)、[video-prompt-contract](../compiler/video-prompt-contract.md) |
| `review/` | [acceptance-regressions](../review/acceptance-regressions.md)、[director-control-retake](../review/director-control-retake.md)、[fight-diagnostics](../review/fight-diagnostics.md)、[higgsfield-troubleshoot](../review/higgsfield-troubleshoot.md)、[production-checks](../review/production-checks.md) |
| `platform/` | [IMAGE-MODEL-SPECS](../platform/IMAGE-MODEL-SPECS.md)、[MODEL-SPECS](../platform/MODEL-SPECS.md)、[higgsfield-gpt-image-2-reference-sheet-workflow](../platform/higgsfield-gpt-image-2-reference-sheet-workflow.md)、[higgsfield-gpt-image-2](../platform/higgsfield-gpt-image-2.md)、[higgsfield-image-shots](../platform/higgsfield-image-shots.md)、[image-models](../platform/image-models.md)、[jimeng-seedream](../platform/jimeng-seedream.md)、[model-spec-maintenance](../platform/model-spec-maintenance.md) |
| `platform/seedance-2-5/` | [higgsfield-seedance-2-5-mode-playbooks](../platform/seedance-2-5/higgsfield-seedance-2-5-mode-playbooks.md)、[higgsfield-seedance-2-5-vfx-pipeline](../platform/seedance-2-5/higgsfield-seedance-2-5-vfx-pipeline.md)、[higgsfield-seedance-2-5](../platform/seedance-2-5/higgsfield-seedance-2-5.md)、[template-omni-reference-2-5](../platform/seedance-2-5/template-omni-reference-2-5.md) |
| `platform/seedance-2-0/` | [seedance-2-0-reference](../platform/seedance-2-0/seedance-2-0-reference.md) |

[共享约束](../compiler/negative-constraints.md)仅作适用风险菜单，按本镜风险选用，不全量附到复制正文。
