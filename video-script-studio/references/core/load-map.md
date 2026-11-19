# 最小加载与规则归属

本页是任务路由与读取范围的唯一维护点。根入口负责总控工作流，四个专业 Skill 负责执行边界，下表模块负责各自详规；其他模块只引用，不再维护另一套强制全读列表。按任务读取适用章节是完整读取该章节，不是仅看grep命中。工具截断时按offset续读所选章节；未读不得记已读。

## 专业执行入口

| 当前阶段/任务 | 专业 Skill | 读取边界 |
|---|---|---|
| 制作调度、恢复、修改影响与全范围交付 | [总控](../../SKILL.md) | 工作流、项目记录、授权；不整包加载专业库 |
| 资产/画风/布局设计与修改 | [美术](../../skills/video-asset-designer/SKILL.md) | 资产依据/总表、样本、适用图像/风格/空间模板 |
| 规划、节拍、分镜、摄影/表演/动作 | [导演](../../skills/video-shot-director/SKILL.md) | 预算、叙事、导演、执行/节奏及内容触发模块 |
| 方案到视频提示词、平台参数/参考 | [编译](../../skills/seedance-prompt-compiler/SKILL.md) | 视频契约、导演编译/模板、所选模型与提交检查 |
| 阶段/全稿质检、结果诊断与返工 | [质检](../../skills/video-production-reviewer/SKILL.md) | 检查对象当前规则、分层证据、症状相关返工模块 |

本表决定加载入口；下方内容触发决定当前责任 Skill 要读的章节，不因转阶段重复整套加载。所有详规文件的机器可读责任映射见 [工作流规格](../../workflow-spec.json)，共享文件仍只维护一份。

## 读取纪律

1. 完整制作先读总控入口和 [工作流](studio-workflow.md)，按阶段读对应专业 Skill；直接专业任务先读对应入口、交接与授权，不额外全读总控专业资料。识别本轮输出类型、范围、授权和已有证据；连续制作逐阶段加载，任务不是一律完整制作。
2. 首次视频创作/完整改写只读各文件页首“本页导航｜首次完整视频必读”列出的章节：[视频契约](../compiler/video-prompt-contract.md)（全文）、[编译模板](../compiler/template-general-director-2-5.md)、[导演编译](../compiler/director-compiler.md)、[叙事规划](../director/narrative-planning.md)、[导演分镜](../director/directorial-shot-design.md)、[电影级导演创作法](../director/cinematic-directing-craft.md)、有人物时 [表演](../director/higgsfield-acting.md)；首次完整创作另读 [完整演出范本](../compiler/template-full-performance-example.md)。其余章节由下方“按内容自动接入”触发。选定章节读完整，模板填写区与实际采用示例不截读。
3. 已授权局部修词/修错：读当前契约、受影响条目/依赖/接缝、对应规则及修改后复查。未变且未受影响内容可以引用原证据/版本，不重加载全部方法库，不再请求同一授权。新设计、改剧情/对白/布局仍按当前推进模式和授权边界的样本流程。
4. 人物接表演与适用FACS；非人只读非人适配及通用行为，不套人类器官。对白/声效接音频适用章节，空间/场景接布局与总表，动作接动作导演。纯景观、产品、音频或工具咨询不强制人物/故事模板。
5. 仅使用Higgsfield平台/具名控件/执行工具时读取平台指南和相应模块；普通文本编排不因知识库存在就额外加载Cinema、Canvas、CLI等。
6. Seedance未指定版本沿入口默认2.5：读2.5对应模式与实际输出模板。2.0/Pro只在用户指定、模型比较或对应诊断时加载；不因“任何Seedance”全读2.0。编辑/延伸选实际模型的源时间线章节。首次创作读 [2.5 模块](../platform/seedance-2-5/higgsfield-seedance-2-5.md) 的速查、共享叙事规划、模式路由、参数面、核心公式、参考职责、多参考五步、长视频阶段、括号语法、参考图视频音频职责、硬限制、提交前检查与项目约定；真人角色公式、编辑/延伸/组合模式、情绪运镜术语、2.0/2.5 选择和 Dreamina 独有功能在对应任务时读取。
7. 规格只读输出模态和所选模型条目；过期时读模型规格维护。参考风格只读当前项目美术与适用转译章节。未生成结果记待核验。
8. 实际读取与正文落点归既有project/总表；没有工作区在块外说明。读取减少不减少规则落实、语义审阅或适用自动检查。

## 按内容自动接入

**按内容自动接入**（唯一触发表：无需用户点名模块；每项写明读什么、交付前必须落实什么证据。实际读取、正文落点和四态结果按 [统一调用与验收总表](../review/production-checks.md#统一调用与验收总表) 的调用记录登记）：

- 多季多集规划、续写新集、跨集复用资产或共享设定修改：读[多季多集：共享与独立文件](project-workspace.md#多季多集共享与独立文件)和[资产总表](../asset/asset-registry.md#多季多集的登记范围)，区分系列/季/集权威、共享版本与本集状态；不复制共享设计、不依赖模型跨文件记忆。**证据：**完整季集身份、实际共享来源及采用版本、本集受控工具输入、前集结尾承接、改动实际影响的集数/Clip和复核范围；本集或单表检查不冒充整季/跨集通过。
- 任何视频提示词，包括单条、无对白及改写：读 [叙事规划](../director/narrative-planning.md)、[电影级导演创作法](../director/cinematic-directing-craft.md)、[导演决策流程](../director/directorial-shot-design.md#导演决策流程)、[导演执行稿（含预演校对）](../director/directorial-shot-design.md#导演执行稿含预演校对)、[导演编译](../compiler/director-compiler.md)、[导演模板](../compiler/template-general-director-2-5.md)、[摄影规格与可见结果](../director/higgsfield-camera.md#摄影规格与可见结果)；完整创作/改写另读演出范本。**证据：**写生成正文前的当前执行稿及依赖版本、主创导演阐述（视听母题、名场面、权力调度、动静曲线与情绪声景）、稿内预演发现/修复与可编译依据；整场变化/主次、观众信息、调度和切/留/删并主方案，逐Clip时轴与正文映射。预演与定稿在directing内完成，不新建阶段/稿件/确认点；关键设计未过回导演，局部未变复用有效原证据，不先编译再补签
- 导演张力诊断（“拍得平、像流水账、全固定、缺电影感、缺名场面”或整场情绪/压迫感偏弱）：完整读 [电影级导演创作法](../director/cinematic-directing-craft.md)，用 5 行主创导演阐述重定视听母题、1–2 个名场面镜头、高低位/框中框构图、动静运镜曲线、Clip 内 J-Cut/L-Cut 与情绪声景，清除全固定惰性与跨镜套话。**证据：**主创导演阐述落点、具体名场面镜头、动静反差与声景正文引文；不得以堆叠形容词或无动机运镜冒充电影感
- 剧情新写、整场/整批重编、紧急戏或“太慢/操作教程”诊断：完整读[配时节拍与时间守恒](../director/beat-budget.md)，先锁成片预算、并行时钟与可省略手续，再细写。修改切点/分组必须逐拍对账；咨询只交方案，局部修词复用已有锁定范围。 **证据：**已锁节拍预算与实际镜段映射；适用完整剧情编译运行 `beat_budget_lint.py` 对账，工具只核算术/哈希，节奏语义人工审阅。
- 全片视频规划、分批展开、续批或一次交付全片：读 [全片规划与分批交付](../director/narrative-planning.md#全片规划与分批交付)，区分节拍、场景导演方案、交付批次与生成Clip；继承现有节拍目录，样本选当前授权范围，逐批及全片复核覆盖与接缝。 **证据：**节拍→场景/段落→批次→Clip映射；样本代表性/授权范围；每批内部覆盖与前后接缝，最终全片按成片顺序通读；未知后批/未生成媒体不得追认通过
- 继续新批次、跨会话续写、场景跨批或Clip重新分组：先读 [全片与跨批次继承](../director/directorial-shot-design.md#全片与跨批次继承) 和 [项目记录](project-workspace.md)，继承全片方法版本、本场辅助范围及成片相邻Clip方案；换批不重选影片，缺记录标继承待核对，不静默重置。 **证据：**全片/场景方法版本、Clip适用范围、成片相邻接缝、辅助维度兼容性；换批不重选，缺来源标待核对；核心方法变更需授权依据、影响范围及待复核状态，未变内容不重审
- 首次导演设计、整体改写或新增导演问题：先读 [影片方法参考](../director/directorial-shot-design.md#影片方法参考)，从剧本问题选择主参考影片及按需辅助场景，核实际来源/证据状态并记录转化落点。已有方法的局部修订复用原证据；不适用或无法核验时明确边界，不硬套或编造看片记录。 **证据：**本片问题、影片/场景职责、实际来源及核验状态、方法转化与正文落点、不采用项；候选不冒充已看片，不适用需说明；局部未变引用原证据
- 新写/改写视频镜头方案或诊断运镜（含固定镜头）：先按导演决策确定观看任务，再完整读 [逐镜摄影决策与运镜验收](../director/higgsfield-camera.md#逐镜摄影决策与运镜验收)，并读 [运镜控制](../director/higgsfield-camera.md) 的适用运动类别、组合运镜控制、微运动距离与单一运动规则；固定镜也说明停留的观看理由，不为调用模块强加移动。涉及运镜视频参考时另读参考迁移与读取边界，平台具名预设另核所选模型支持。记录采用/不采用运动的理由、路径、时长与终点；已确认且未变的镜头可引用原证据。 **证据：**实际章节、观看目的、固定/运动的选择依据；运动的视点、主体、路径、时间/距离与终点一致，预设支持另核；固定不强加运动
- 视频摄影/光学设计、焦点/景深改写或“缺摄像机、镜头、光圈”等细度诊断：完整读[摄影规格与可见结果](../director/higgsfield-camera.md#摄影规格与可见结果)及[摄影与光学设计校对](../director/higgsfield-camera.md#摄影与光学设计校对)，导演先定规格，编译保留到正文，不只在块外记录。**证据：**每条 `[镜头]` 的摄影机/画幅及镜头基准，每个真实镜头起始 `摄影：` 的焦距/等效基准、光圈、拍摄高度/角度、焦点与景深效果；规格与段头/调度/运动相容，例外有具体依据；不以参数表冒充可读性或生成实测
- 静帧、关键帧、分镜图或资产图的构图设计/改写：读 [图像景别与构图](../platform/higgsfield-image-shots.md) 的适用景别、角度与公式；静帧运动词只表达运动暗示，不当视频路径。资产板仍遵守其版式与中性展示契约，不强加戏剧角度。 **证据：**景别、角度、主体位置与用途一致；资产版式保留，运动暗示不冒充视频运动
- 新写/整体改写/批量续写完整视频，或用户指出“太粗、像摘要、不能拍、空间混乱”：完整读 [逐镜可执行性与防摘要化](../director/shot-executability.md)，执行六问、空间不漂移、三轮语义检查、[完整演出的默认生成与返修](../director/shot-executability.md#7-完整演出的默认生成与返修)和样本细度继承；此检查不能由格式lint替代。 **证据：**六问落实到现有字段，拍摄、生成负荷、剪辑因果三轮语义检查的当前镜段发现与修复；低镜数按[节奏规则](../director/shot-rhythm.md#低镜数与概述长镜专项复查)专项复查。字段齐全、覆盖哈希或零退出码不能替代。
- 提示词新写、改写或含糊/冲突诊断：读 [提示词工程](../compiler/higgsfield-prompt.md) 的对应表达、冲突处理与诊断章节；完整视频格式归导演模板，短格式字数经验不覆盖完整演出。摄影术语不确定时查 [摄影词汇](../director/vocab.md)，不整份加载。 **证据：**原问题、采用规则与正文落点；不另造重复格式或套短格式字数上限
- 生成失败、运镜失效、身份/空间漂移或约束冲突：从 [返工诊断](../review/director-control-retake.md) 进入 [故障排查](../review/higgsfield-troubleshoot.md)，按症状选 [共享约束](../compiler/negative-constraints.md) 及所选模型失败模块；仅编写时按已识别风险选预防条目，不粘整表，不把文档建议当成生成通过证据。 **证据：**当前结果、时间段、期望与实际差异、最小修复及复验
- 人物表演（含动作、无对白和背景人物）：[acting](../director/higgsfield-acting.md) 人物档案、身体、眼神与验收规则及 [FACS 身体微反应](../director/higgsfield-facs.md#物理微节拍脸以外的身体physical-micro-beats--the-body-beyond-the-face)；精细表情、特写按需读完整 FACS 工作流。非人角色读 [非人适配](../director/higgsfield-acting.md#非人角色表演适配)，不默认用人类 FACS。 **证据：**刺激—视线/判断—可见反应—行动，按景别写入演出；不是只声明“有情绪”
- 有动物、奇幻生物或其他非人角色表演：读 表演模块的通用行为原则及[非人角色表演适配](../director/higgsfield-acting.md#非人角色表演适配)。**证据：**已定解剖结构、拟人化边界及可见行为；不默认套人类AU
- 多角色同框、说话权轮换或非主体僵硬诊断：读 [多角色持续参与与防僵硬检查](../director/higgsfield-acting.md#多角色持续参与与防僵硬检查)，按当前构图逐角色/群演组核持续任务、反应时机、后续状态与交接，遮住主角反查；有结果时区分文字缺项与同框负荷，静帧不证明动态通过。 **证据：**逐人/群演组的任务或有意静止依据、刺激与反应时机、持续状态与交接原句；遮住主角仍可读，角色感知/主次成立；动态结果与文本分别验收，不凭字段或静帧判通过
- 单人近景/特写/反打中涉及视线、对视或看向画外人物：读 [单人镜头的视线与对视](../director/directorial-shot-design.md#单人镜头的视线与对视)。**证据：**每个单人镜头写明视线落在画面哪一侧镜头外、偏高或偏低；相接两镜方向相反、高低对应身高；正文不写“与画外X对视”。
- 双人/多人互动（包括无对白、正反打和有关系旁观者）：完整读 [互动闭环](../director/higgsfield-acting.md#双人和多人互动闭环)，将关键听者/旁观者的触发、反应过程、余态和主体接续落实到正文；首次写此类场景或诊断反应偏弱时读 [三人演出小样](../director/template-ensemble-reaction.md)，不能只查 `互动：` 是否存在。 **证据：**各关键听者/有关系旁观者的刺激、可见反应过程、余态与主体接续；取景、人数和说话权切换对应，不平均加戏
- 剧情创作与改写：[scene-engine](../director/higgsfield-scene-engine.md) 内部检查目标、障碍、策略、反转与价值变化；专门审计时才展示报告，不给无人风景或纯功能演示强加反转。 **证据：**目标、阻力、策略和信息变化；不为填表新增反转
- 多场景、关联提示词或分镜交付：[shotlist](../director/higgsfield-shotlist-director.md)，沿用素材、编号、状态和工具检查；仅需提示词时交块结构，分镜任务按其原生 HTML 等契约交付。 **证据：**素材、编号、状态与项目总表一致并有工具检查结果；交付形态与任务一致（块结构或原生 HTML）。
- 对白、具体声效、音乐同步或附带音轨：[audio](../director/higgsfield-audio.md)，先区分原样输出、节奏驱动和表演参考；纯音频任务保留原输出。含剧情对白、梦话/旁白或语气不合语境的诊断，另读[对白语气与语境校对](../director/higgsfield-acting.md#对白语气与语境校对)。 **证据：**说话人、原句、声源、语境与可听指令；有转折需核相邻句与演出/发声窗一致。画外说话者不因此入画，纯画外声不强制FACS
- 角色进出门或方向颠倒诊断：[门槛方向锁定](../asset/spatial-layout.md#32-进出门门槛方向锁定)，核对具名门两侧的状态转移，不以进出画判断。 **证据：**用户意图与正文还原出的具名门起始侧→目标侧一致；定位秒、动作、末态与相邻镜不反向、不重跨；实际结果另核
- 场景参考、空间调度或跨镜持物：读 [空间布局](../asset/spatial-layout.md)、[资产总表](../asset/asset-registry.md)。**证据：**环境内容划分依据，同版地标/连接、身体左右与构图自由；图号时段、弃用图删除与无悬空引用；场景整张无角色/生物/道具，视频另落实站位与物件落位
- 关键事件表现、角色/手部/接触特写：读 [事件突出与细节特写](../director/directorial-shot-design.md#事件突出与细节特写)及表演模块。**证据：**事件准备/接触、必要反应与余波的具体落点；特写刺激、可见变化、手别/持物与切回状态
- 多镜、跨空间、短Clip或重组生成：读 [生成分组验收](../director/narrative-planning.md#生成分组与短段例外验收)。**证据：**合并候选、保留短段的理由、生成范围→成片区间映射
- 跨 Clip 改写、重排或相邻 Clip 接缝：读 [独立生成与同场切镜](../director/narrative-planning.md#独立生成与同场切镜) 与 [动作同步、接缝去重与整场节奏](../director/narrative-planning.md#动作同步接缝去重与整场节奏)。**证据：**逐缝核位置、朝向/视线、左右手持物、动作相位/动量、可见情绪与气息；区分状态延续与精确相位依赖；先后/并行共用事件时钟，前尾后首不重演；同场剪切不是每条结束整场戏，不仅凭“接前段”判失败或“停稳”判通过；持久变化与未解线头记 project.md；结构lint不判定可剪接性。
- 并行追逐、分头行动、救援、倒计时等多条行动线：读 [多线叙事与交叉剪辑](../director/narrative-planning.md#多线叙事与交叉剪辑)。**证据：**有效行动线、首次露出/回切/汇合、观众与角色知情、切离期间状态推进及选择单线/交叉的理由；生成凑段不延迟必要叙事线，结构lint不代替此判断。
- 动作、打斗、追逐：[动作导演](../director/fight-director.md)（档案、交锋、三强度与速度轴、联合任务检查）。 **证据：**准备、接触、响应与结果在同一事件时间内成立
- 视频创作、分组调整及新增角色／道具／场景：先读[资产建立门槛](../asset/asset-registry.md#资产建立门槛按独立视频提示词计数)，统计适用独立提示词集合并筛出共享对象；不能用单条多镜头代替多条提示词。 **证据：**所有适用独立提示词的对象使用集合、去重计数、≥2对象的共享资产／相关缺项与单次对象的内联描述；清单对正文人工对账
- 视频新写/改写、续批、光照变化或成片接缝诊断：读 [跨Clip画风与明暗连续性](../asset/higgsfield-style.md#跨clip画风与明暗连续性) 与项目视觉/本场光照版本，逐条落实全片短句、世界光源和变化依据；有结果时核实际接缝，未生成标视觉未验收，文字交付不额外等待全部实图。 **证据：**全片/本场版本、世界光源与反打投影、预期变化依据；有实际结果核前尾后首及基准，文字/静帧/动态证据分别记录；缺证据待核验，修后复核成片两侧接缝
- 视频及图像的风格编写/漏项诊断：读当前项目美术、[资产图先定画风与细节](../asset/higgsfield-style.md#资产图先定画风与细节)与[全片风格短句](../asset/higgsfield-style.md#全片风格短句)，先核资产正文的画法、部位配色和结构细节，再核视频继承，不只在视频补光照。 **证据：**每条视频正文包含同版全局画风/配色短句与本场光照；图像继承适用部分，中性资产布光不强套剧情夜色；不是仅有块标题或色温
- 用户指定模型/平台、准备提交：读 对应模型资料；Higgsfield另读平台指南及相应模式模块。**证据：**版本/来源、输入职责、真实绑定、模式限制；经验不冒充硬上限
- 新建/改写角色、生物、道具、场景资产：按[剧本到设计的最小闭环](../asset/asset-design-basis.md#剧本到设计的最小闭环)和[造型辨识度与身材设计](../asset/asset-design-basis.md#造型辨识度与身材设计)从资料形成可见设计，落实体量/比例、大轮廓、记忆点与功能；首次或相关诊断读[剧本驱动资产小样](../asset/template-story-driven-assets.md)。不把内部依据卡变成用户问卷。 **证据：**明确/推导/待核的区分、关键依据到可见设计与正文的对应、剧情功能结构与状态；同项目相容、跨视图一致。中性展示不烘入剧情夜色，不能以视频风格句替代资产设计
- 人物新设计、重塑或“形象太普通/不像身份性格”的诊断：完整读[人物形象设计](../asset/asset-design-basis.md#人物形象设计身份性格与记忆点)，形成形象命题→具体体型/衣形/习惯→主记忆点→同场对照；性格在视频中由[表演](../director/higgsfield-acting.md)兑现。一次性角色可内联，不扩大资产制作范围。 **证据：**形象命题、可见体型/衣形、主要记忆点、同场对照及有意反差；仅有年龄/身高/职业/性格词或永久怒脸不能通过，语义人工核对。
- 角色资产提示词：完整读取 [角色资产交付规范](../asset/template-character-asset-delivery.md)，按当前推进模式先校准资产样本；仅要角色视频时沿用已确认身份与参考职责，不输出资产提示词，缺素材说明缺项、不自动开启资产制作。 **证据：**六行四格版式、仅面部格完整头部、声纹波形/音色标签及图外完整音色描述（用户明确例外除外）；仅角色视频时沿用已确认身份与参考职责。

## 详规唯一归属

| 内容 | 负责模块 |
|---|---|
| 用户范围与总控调度 | [根入口](../../SKILL.md)与[工作流](studio-workflow.md) |
| 视频格式与模型默认值 | [视频契约](../compiler/video-prompt-contract.md)，责任为[编译Skill](../../skills/seedance-prompt-compiler/SKILL.md)；详规见导演模板与所选模型 |
| 推进模式、授权与阶段样本 | [sample-approval](sample-approval.md) |
| 阶段顺序、每批执行、退回边、交接与局部影响 | [studio-workflow](studio-workflow.md) |
| 配时节拍、整场预算、时间守恒与禁止细写膨胀 | [beat-budget](../director/beat-budget.md) |
| 事件时钟、叙事剪辑、生成分组 | [narrative-planning](../director/narrative-planning.md) |
| 摄影规格、逐镜光学与运镜选择 | [higgsfield-camera](../director/higgsfield-camera.md#摄影规格与可见结果) |
| 导演执行稿与稿内预演定稿 | [directorial-shot-design](../director/directorial-shot-design.md#导演执行稿含预演校对) |
| 主创导演阐述、构图权力语法、反全固定惰性、Clip 内剪辑张力与情绪声景 | [cinematic-directing-craft](../director/cinematic-directing-craft.md) |
| 观看任务、重点、调度、切/留/删并、悬念交叉剪辑节奏 | [directorial-shot-design](../director/directorial-shot-design.md) |
| 逐镜执行信息、反摘要化、六问与三轮语义检查 | [shot-executability](../director/shot-executability.md) |
| 镜长复核、真实镜头计数与证据 | [shot-rhythm](../director/shot-rhythm.md) |
| 人物/非人可见行为、听者与旁观者互动闭环 | [higgsfield-acting](../director/higgsfield-acting.md) |
| 空间设计、参考复用、纯环境转译、进出门方向 | [spatial-layout](../asset/spatial-layout.md) |
| 资产建立门槛、独立提示词计数、中文命名、文件、图号、源图和Clip映射 | [asset-registry](../asset/asset-registry.md) |
| 资产外观从故事推导、身材/辨识度设计、设计链、功能推演、双向核对与状态图计划 | [asset-design-basis](../asset/asset-design-basis.md) |
| 资产图先定画风与细节、全片风格短句、视觉参考转译与局部光色 | [higgsfield-style](../asset/higgsfield-style.md) |
| 三层验收、复查闭环和工具边界 | [production-checks](../review/production-checks.md) |
| 跨会话项目记录和依赖回写 | [project-workspace](project-workspace.md) |
| 多季多集文件分层、共享版本与集间继承 | [project-workspace](project-workspace.md#多季多集共享与独立文件)；资产格式仍归asset-registry |
| 离线模型规格信任与更新 | [model-spec-maintenance](../platform/model-spec-maintenance.md) |

## 文件索引（按目录，按需读取，不是全读清单）

只用于定位文件；读什么由上方两节决定。文件→责任 Skill 映射见 [工作流规格](../../workflow-spec.json)。

| 目录 | 内容 | 文件 |
|---|---|---|
| `core/` | 总控 | [load-map](load-map.md)、[project-workspace](project-workspace.md)、[sample-approval](sample-approval.md)、[studio-workflow](studio-workflow.md) |
| `asset/` | 美术 | [asset-design-basis](../asset/asset-design-basis.md)、[asset-registry](../asset/asset-registry.md)、[higgsfield-character-design](../asset/higgsfield-character-design.md)、[higgsfield-style](../asset/higgsfield-style.md)、[spatial-layout](../asset/spatial-layout.md)、[template-character-asset-delivery](../asset/template-character-asset-delivery.md)、[template-story-driven-assets](../asset/template-story-driven-assets.md) |
| `director/` | 导演 | [beat-budget](../director/beat-budget.md)、[cinematic-directing-craft](../director/cinematic-directing-craft.md)、[directorial-shot-design](../director/directorial-shot-design.md)、[fight-camera-guide](../director/fight-camera-guide.md)、[fight-director](../director/fight-director.md)、[fight-fight-design](../director/fight-fight-design.md)、[higgsfield-acting](../director/higgsfield-acting.md)、[higgsfield-audio](../director/higgsfield-audio.md)、[higgsfield-camera](../director/higgsfield-camera.md)、[higgsfield-facs](../director/higgsfield-facs.md)、[higgsfield-scene-engine](../director/higgsfield-scene-engine.md)、[higgsfield-shotlist-director-historical-calibration](../director/higgsfield-shotlist-director-historical-calibration.md)、[higgsfield-shotlist-director](../director/higgsfield-shotlist-director.md)、[narrative-planning](../director/narrative-planning.md)、[shot-executability](../director/shot-executability.md)、[shot-rhythm](../director/shot-rhythm.md)、[template-ensemble-reaction](../director/template-ensemble-reaction.md)、[vocab](../director/vocab.md) |
| `compiler/` | 编译 | [director-compiler](../compiler/director-compiler.md)、[higgsfield-prompt](../compiler/higgsfield-prompt.md)、[negative-constraints](../compiler/negative-constraints.md)、[seedance-bilingual-json](../compiler/seedance-bilingual-json.md)、[template-full-performance-example](../compiler/template-full-performance-example.md)、[template-general-director-2-5](../compiler/template-general-director-2-5.md)、[video-prompt-contract](../compiler/video-prompt-contract.md) |
| `review/` | 质检 | [acceptance-regressions](../review/acceptance-regressions.md)、[director-control-retake](../review/director-control-retake.md)、[fight-diagnostics](../review/fight-diagnostics.md)、[higgsfield-troubleshoot](../review/higgsfield-troubleshoot.md)、[production-checks](../review/production-checks.md) |
| `platform/` | 平台与模型规格 | [AUDIO-MODEL-SPECS](../platform/AUDIO-MODEL-SPECS.md)、[IMAGE-MODEL-SPECS](../platform/IMAGE-MODEL-SPECS.md)、[MODEL-SPECS](../platform/MODEL-SPECS.md)、[higgsfield-gpt-image-2-reference-sheet-workflow](../platform/higgsfield-gpt-image-2-reference-sheet-workflow.md)、[higgsfield-gpt-image-2](../platform/higgsfield-gpt-image-2.md)、[higgsfield-guide](../platform/higgsfield-guide.md)、[higgsfield-image-shots](../platform/higgsfield-image-shots.md)、[higgsfield-models](../platform/higgsfield-models.md)、[image-models](../platform/image-models.md)、[model-guide](../platform/model-guide.md)、[model-spec-maintenance](../platform/model-spec-maintenance.md) |
| `platform/seedance-2-5/` | Seedance 2.5（默认） | [higgsfield-seedance-2-5-mode-playbooks](../platform/seedance-2-5/higgsfield-seedance-2-5-mode-playbooks.md)、[higgsfield-seedance-2-5-vfx-pipeline](../platform/seedance-2-5/higgsfield-seedance-2-5-vfx-pipeline.md)、[higgsfield-seedance-2-5](../platform/seedance-2-5/higgsfield-seedance-2-5.md)、[template-omni-reference-2-5](../platform/seedance-2-5/template-omni-reference-2-5.md) |
| `platform/seedance-2-0/` | 2.0/Mini/1.5 Pro，仅指定或诊断时 | [higgsfield-seedance-engine-rules](../platform/seedance-2-0/higgsfield-seedance-engine-rules.md)、[higgsfield-seedance-failure-modes](../platform/seedance-2-0/higgsfield-seedance-failure-modes.md)、[higgsfield-seedance-hell-grind](../platform/seedance-2-0/higgsfield-seedance-hell-grind.md)、[higgsfield-seedance-production-patterns](../platform/seedance-2-0/higgsfield-seedance-production-patterns.md)、[higgsfield-seedance-vfx-dialogue-timing](../platform/seedance-2-0/higgsfield-seedance-vfx-dialogue-timing.md)、[higgsfield-seedance-vfx](../platform/seedance-2-0/higgsfield-seedance-vfx.md)、[higgsfield-seedance](../platform/seedance-2-0/higgsfield-seedance.md)、[production-benchmarks](../platform/seedance-2-0/production-benchmarks.md) |
| `templates/genre/` | 题材写法参考 | [template-01-cinematic-action-chase](../templates/genre/template-01-cinematic-action-chase.md)、[template-03-horror-atmosphere](../templates/genre/template-03-horror-atmosphere.md)、[template-04-fashion-editorial](../templates/genre/template-04-fashion-editorial.md)、[template-05-sci-fi-vfx](../templates/genre/template-05-sci-fi-vfx.md)、[template-06-portrait-character-intro](../templates/genre/template-06-portrait-character-intro.md)、[template-07-landscape-establishing-shot](../templates/genre/template-07-landscape-establishing-shot.md)、[template-08-comedy-social-media](../templates/genre/template-08-comedy-social-media.md)、[template-09-romantic-intimate](../templates/genre/template-09-romantic-intimate.md)、[template-10-dance-music-performance](../templates/genre/template-10-dance-music-performance.md)、[template-anime-animation](../templates/genre/template-anime-animation.md) |
| `templates/technique/` | 技法范例 | [template-action-example-xianxia](../templates/technique/template-action-example-xianxia.md)、[template-facs-expression-beats](../templates/technique/template-facs-expression-beats.md)、[template-footage-vfx-transform](../templates/technique/template-footage-vfx-transform.md)、[template-global-style-prefix](../templates/technique/template-global-style-prefix.md)、[template-multi-character-anchor](../templates/technique/template-multi-character-anchor.md)、[template-single-character-position](../templates/technique/template-single-character-position.md)、[template-speech-bubble](../templates/technique/template-speech-bubble.md)、[template-staging-reference](../templates/technique/template-staging-reference.md)、[template-subtitle](../templates/technique/template-subtitle.md)、[template-top-down-map](../templates/technique/template-top-down-map.md)、[template-worked-example-two-character](../templates/technique/template-worked-example-two-character.md) |
| `templates/worksheets/` | 工作表 | [template-9-question-character-sheet](../templates/worksheets/template-9-question-character-sheet.md)、[template-character-web](../templates/worksheets/template-character-web.md)、[template-premise](../templates/worksheets/template-premise.md)、[template-story-spine](../templates/worksheets/template-story-spine.md)、[template-style-sheet](../templates/worksheets/template-style-sheet.md)、[template-world-sheet](../templates/worksheets/template-world-sheet.md) |

[共享约束](../compiler/negative-constraints.md)仅作适用风险菜单，按本镜风险选用，不全量附到复制正文；字幕/气泡模板仅在用户明确要求时使用。
