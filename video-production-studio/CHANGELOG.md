# 更新日志（video-production-studio）

本文件记录核心架构演进里程碑；具体现行规则以 `SKILL.md` 及 `references/` 下各唯一负责模块为准。

## 2026-11-29 · 导演层第一性原理架构重构：确立 L1–L4 优先级宪章、外扩/内爆主景别战略与 60 秒闭眼放电影终审
- **根治“合规反噬导演、情绪高潮乱切特写、打补丁循环”**：在 [directorial-shot-design.md](references/director/directorial-shot-design.md) 与 [SKILL.md](SKILL.md) 顶层确立 **《导演第一性原理宪章（`L1 > L2 > L3 > L4`）》**——① **L1 物理现实与活人人性**（载体、因果时钟与人性本能不可违背）；② **L2 先锁逐镜《景别骨架》再定其他一切**（写任何运镜、焦段、微表情前先把整条 Clip 的逐镜景别序列定死并公示于速览卡，建立外扩型高潮全景/后拉 vs 内爆型高潮特写矩阵，后续填血肉只能服从已定景别，严禁中途为凑微表情或焦段偷改景别）；③ **L3 连续观片流与大气呼吸**（史诗段主动允许 4–6 镜大气呼吸，废除“凑 8–9 镜 3 秒切菜”与“焦段轮盘赌”）；④ **L4 平台防错永远服从 L1–L3**（`≤8 参考`、`L-Cut 闭唇`、`零撞焦`、`3秒阈值` 绝不可反向阉割物理、人性与景别气场）。
- **PG-13 / YouTube 防黄标克制受创定律与自动拦截**：在 [negative-constraints.md](references/compiler/negative-constraints.md) 与 [production-checks.md](references/review/production-checks.md) 确立默认 YouTube 绿标安全底线（严禁正文写开放性皮肉撕裂、鲜血喷溅/狂涌/滴落、血花、血泥、血污、浴血、带血箭杆等露骨血腥画面，改用衣物划破撕口、局部深暗湿渍、物理冲击震沉与受创肢体失力表现剧痛；确需 R 级血腥须块外声明 `R级血腥豁免：<理由>`），在 `scripts/director_contract_lint.py` 新增 `gore_youtube_safety_warnings()` 接入 `boundary_warnings()` 并补全单测。
- **双 Skill 联动升级：上游定“场级导演意图”，下游走“全集 `蓝图/` 先行 → 独立红队全集预审修零 → 锁死蓝图按批忠实编译”**：
  - 上游 `screenplay-studio`（`SKILL.md` / `04-narrative-direction.md` / `01-preflight-and-delivery.md` / `07-script-review.md`）新增场级导演意图锁定（每场/S 级名场面的视觉尺度基调〔外扩全景孤绝 / 内爆近景暗涌 / 隔障双主体同框〕、关键声场与对方接收渠道〔声音真空低语＋看懂 vs 破风嘶喊＋听见〕及不可删物理宿主载体），保持剧本纯故事可读性而不混入 30 秒模型切分；
  - 下游 `video-production-studio`（[SKILL.md](SKILL.md)、[project-workspace.md](references/core/project-workspace.md)、[sample-approval.md](references/core/sample-approval.md)、[studio-workflow.md](references/core/studio-workflow.md)、[production-checks.md](references/review/production-checks.md)）将 `蓝图/` 确立为 `directing` 唯一真相源——默认不打断用户审批，先一口气拉通全集《导演蓝图》落盘 `蓝图/` 并拉起独立审片子代理全集审零锁死（第一关蓝图红队），再按批忠实编译提示词并过第二关成品红队，严禁编译期偷改蓝图景别或删宿主载体。
- **清扫全库亲特写偏置并升级审片第一闸**：同步修正 [cinematic-directing-craft.md](references/director/cinematic-directing-craft.md)（拆分内爆/外扩双轨高潮）、[higgsfield-camera.md](references/director/higgsfield-camera.md)（补入“史诗广角全景/代价后拉”首行）、[shot-rhythm.md](references/director/shot-rhythm.md)（明确外扩史诗 4–6 镜正当性）、[template-general-director-2-5.md](references/compiler/template-general-director-2-5.md)（速览卡落笔前先锁 `景别骨架`），并在 [production-checks.md](references/review/production-checks.md) 独立红队最前端置入 **0. 60 秒闭眼放电影终审（高于一切条文与 lint，L1–L3 一票否决）**；补全回归单测。

## 2026-11-28 · 补齐「写实武术指导与近战防穿模编舞」并实施动作模块按需分流
- **新增轻量武指规则卡与写实近战范本**：新增 [fight-choreography.md](references/director/fight-choreography.md)（格斗力学四拍、三层距离转化、短刃/软兵器锁链张力三态/人兽写实近战/水下浅滩冰面介质阻力、以及 AI 事前防穿模武指五律）与单条 20 秒原创范本 [template-melee-example.md](references/compiler/template-melee-example.md)（浅滩断岩·短刃与断链反杀铁甲鳄兽，完整通过合同、预检与节奏三套自动检查）；同步在 [fight-diagnostics.md](references/review/fight-diagnostics.md) 补全写实近战/锁链软化/人兽接触漂移诊断条目。
- **按需分流、绝不全包一起读**：改造 [load-map.md](references/core/load-map.md) 与 [fight-director.md](references/director/fight-director.md) 动作路由，将原先 5 份打斗文档打包全读拆为“基础双卡（`fight-director` 跳读 + `fight-camera-guide`）＋ 题材互斥分支（写实近战读 `fight-choreography` + `template-melee-example`，奇幻群战读 `template-action-example`，范本二选一不双读；`fight-fight-design` 仅需骨架时读；`fight-diagnostics` 仅审片/返修时读）”，保持 `SKILL.md` 零膨胀。

## 2026-11-29 · 第一性原理再补三项 P0 审片硬规：关系同框全景优先、单人视线与背景拓扑锁死、点名呼唤听后反应闭环
- **堵死“拆成单人盒对空气说＋被呼唤者无反应”盲区**：针对 `Clip 8-3` 实测暴露的导演调度问题，在 [directorial-shot-design.md](references/director/directorial-shot-design.md) 与 [production-checks.md](references/review/production-checks.md) 红队「叙事因果眼 / 场记眼 / 导演眼」确立三条 P0 硬规：① **关系与物理阻隔优先同框全景律**（人兽隔海诀别、悬殊体量或物理阻隔本身即核心冲突时，严禁机械拆成互不见面的单人 85mm 特写正反打，须优先用深焦纵深全景/过肩双主体同框拍清“谁在隔着什么对谁说”，再辅以特写与回应镜）；② **单人说话视线与背景拓扑锁死律**（单人向画外目标说话须在 `摄影：` 正面写明朝向＋左/右偏高/偏低视线落点，禁 `同轴特写` 盯镜头及把画外目标/火海错塞背景）；③ **点名呼唤与情感核心句听后反应闭环律**（台词点名呼唤对象后须切出其动态听后回应）。
- **脚本自动拦截与单测回归**：在 `scripts/director_contract_lint.py` 新增 `single_shot_gaze_geometry_warnings` 与 `vocative_response_closure_warnings` 并接入 `boundary_warnings()`，在 `scripts/tests/test_first_principles_upgrades.py` 补全回归单测。

## 2026-11-28 · 第一性原理四项底层防漏升级：宿主载体、高危反木头人、杀机时钟与尾镜物理刹停
- **堵死四类系统性审查盲区**：针对实测中单条 Clip 暴露的“把船上笼子放到岸上、看着孩子被烧却闭唇僵立、瞄准半天不射、尾镜狂奔仅留 0.6s 收稳导致半动作截断”四重硬伤，在 [narrative-planning.md](references/director/narrative-planning.md)、[director-compiler.md](references/compiler/director-compiler.md) 与 [production-checks.md](references/review/production-checks.md)（独立红队五只眼睛 P0 硬打回条款）确立四条第一性原理定律：① **物理宿主载体绑定律**（船/舰等空间载体属 P0 不可裁剪拓扑锚，压参考数时宁可降级小道具也不删船留孤笼）；② **高烈度生死危机反木头人红线**（L-Cut 闭唇仅用于克制倾听文戏，至亲遇险/绝命拉扯严禁套用闭唇僵立模板冻结活人情绪，同步补齐上游 `screenplay-studio/references/07-script-review.md` 危机本能呼喊审稿）；③ **杀机时钟律**（射手锁靶不悬停干瞄 >3s 或跨半条 Clip 不射，同条不叠两段纯瞄空转）；④ **尾镜物理刹停律**（高速奔跑/扑冲/跟移不得硬塞进 3–4s 短尾镜且只留 `<1.0s` 急刹，须拆出独立静态到位/锁靶尾镜或留足 `≥1.2s` 落地稳姿）。
- **脚本自动拦截与单测回归**：在 `scripts/director_contract_lint.py` 新增 `spatial_carrier_warnings`、`crisis_freeze_warnings`、`aiming_stall_warnings` 与 `tail_braking_warnings` 四项自动检测并串联至 `boundary_warnings()`，在 `scripts/tests/test_first_principles_upgrades.py` 补全失败/通过全量回归单测。

## 2026-11-27 · 必读摄影与导演工艺补入「高冲击视角与动力学机位工具箱」
- **合理触发、克制选用**：在摄影规范主卡 [higgsfield-camera.md](references/director/higgsfield-camera.md) 增设「高冲击视角与动力学机位工具箱」，将 **FPV 穿行/俯冲、第一人称主观 POV、虫视/贴地极低仰拍、正顶上帝俯拍、绑身镜头（Snorricam）、希区柯克滑动变焦（Dolly Zoom）、急推/高速甩镜、荷兰角/贴脸鱼眼、穿物过障视角** 纳入主流程决策菜单，明确“动机先于奇观、昂贵子弹不滥射”的戏剧触发条件与 Seedance 2.5 稳定可执行写法及防翻车红线；同步在首次必读的 [cinematic-directing-craft.md](references/director/cinematic-directing-craft.md) §3/§6、[fight-camera-guide.md](references/director/fight-camera-guide.md) 高强度档位与 [load-map.md](references/core/load-map.md) 自动路由建立直连（并按需联接 [higgsfield-camera-catalog.md](references/director/higgsfield-camera-catalog.md)）。
- **脚本识别与单测回归**：更新 `scripts/director_contract_lint.py` 补全对希区柯克变焦、绑身镜头、子弹时间、虫视、鱼眼、第一人称主观 POV 的识别（防误报全固定平视惰性），并在 `scripts/tests/test_cinematic_directing_craft.py` 补全回归单测。

## 2026-11-27 · 创作质量专项升级：导演视觉转译、破格构图与角色提取分化
- **视觉风格与实拍布光升级**：在 [higgsfield-style.md](references/asset/higgsfield-style.md) 与 [higgsfield-style-catalog.md](references/asset/higgsfield-style-catalog.md) 确立“全片定可控区间 → 单镜区间内取值”双层风格渗透法、抽象风格词物理光学转译表、主流画风原型防廉价跑偏清单与“结构写实、表现峰值允许夸张”分层判据，并补齐阴影侧取景、日景防冷光转译、光比/双色温冷暖对冲、防屏幕/法阵冷光色溢、空气粒子五要素与按需收光圈留建筑实感。
- **角色/场景/道具提取与破平均脸词库**：在 [asset-design-basis.md](references/asset/asset-design-basis.md) 补全原文“放大镜式”角色六线索扫描、场景声/味非视觉感官转视觉及道具全片状态轨迹与配色呼应；在 [iconic-character-design.md](references/asset/iconic-character-design.md) 补齐抽屉式骨相五型/眉眼鼻唇/古今发型谱系/四大互斥服装廓形与生活磨损词库、真人自然不对称与按景别取舍肤质、90° 真侧脸单眼防漂浮远眼，以及血亲/家族角色 40%–60% 局部骨相继承与副色呼应边界。
- **导演构图、剪辑、动作与剧本联动**：在 [cinematic-directing-craft.md](references/director/cinematic-directing-craft.md) 补入艺术性破格构图白名单（A 类艺术破格 vs B 类工程穿帮）、奇观与史诗美学构图四件套（具象化天地异象替代抽象光柱）、Eye-Trace 屏幕视线落点连续性、按需创意转场四式与 VO/OS 反差编织纪律，并将 §5 五套对照范例拆至按需查阅的 [cinematic-directing-craft-examples.md](references/director/cinematic-directing-craft-examples.md) 为首次必读瘦身；在 [fight-camera-guide.md](references/director/fight-camera-guide.md) 补齐受击方专属镜头工具箱、镜内速度四拍（明确正常帧率发力变速，非慢镜）、写实发力压缩四要件、弹性单镜动作负载参考及奇幻大招终结防刷人四选一；同步更新 [load-map.md](references/core/load-map.md) 与 [higgsfield-style.md](references/asset/higgsfield-style.md) 路由导航（上游 `screenplay-studio` 同步补齐称呼四轴与降格戏剧力、口语撒碎屑四法、观众零计算直译律及视听可拍性四防线）。

## 2026-11-27 · 提示词代码块首行默认前置 `Clip 批-序｜简短标题`
- **一键复制体验升级**：按用户偏好，在 [video-prompt-contract.md](references/compiler/video-prompt-contract.md) 与 [template-general-director-2-5.md](references/compiler/template-general-director-2-5.md) 约定新稿提示词代码块（` ```text `）第 1 行、`[参考资产]` 正上方默认前置 `Clip 批-序｜简短标题`（纯中文可见事件短题、不含台词或平台参数；旧稿省略仍兼容），便于复制归档与对齐批次。
- **契约校验同步**：更新 `scripts/director_contract_lint.py`，放行符合 `Clip 批-序｜标题` 格式的块内首行并自动校验其与外层 `# Clip` 编号一致（不匹配或其他未归属杂文仍严格报 FAIL），并在 `scripts/tests/test_first_principles_upgrades.py` 补全回归单测。

## 2026-11-27 · 第一性原理根治「主角空窗与群演注水」：Step-0 结构门禁＋自动硬拦截
- **根因治本（观众视角先于镜头技法）**：针对“技术细节全绿却连续两条 Clip 近 1 分钟零主角、全是群演演过程”的结构性盲区，在 [cinematic-directing-craft.md](references/director/cinematic-directing-craft.md) §0 增设「主角在场与反群演注水硬门禁（Step-0 结构初筛）」（禁止盲目继承旧分条壳子精雕空戏，先审主角在场与合龙砍废戏），并在 [production-checks.md](references/review/production-checks.md) 独立红队「叙事因果与观众情绪眼」将该项升格为 **P0 硬打回条款**（连续 2 条/≥30s 零注册主角或单条 >20s 无豁免纯群演一律 P0 BLOCK，绝不拿技术完美给空戏放行）。
- **脚本硬门禁与单测回归**：在 `scripts/studio_check.py` 新增 `protagonist_presence` 检查（配合 `--asset-registry` 识别已登记 `C`/`B` 角色与生物资产：单条 >15s 零主角报 WARN，连续 ≥2 条且累计 ≥30s 零主角直接硬拦截 **FAIL**，支持块外显式 `纯环境/群演建立豁免：<理由>`），并在 `scripts/tests/test_first_principles_upgrades.py` 补全失败/豁免/通过三态单测。

## 2026-11-27 · 实测驱动增量加固：前层刚体遮挡层序律（铁栅/窗棂防穿模）
- **第一性原理防穿模规范**：针对实测中“宽龙头与双角穿模浮到窄铁栅前方”的典型 Z-Order 反转问题，在 [director-compiler.md](references/compiler/director-compiler.md)、[production-special-scenarios.md](references/director/production-special-scenarios.md)、[production-checks.md](references/review/production-checks.md) 与 [director-control-retake.md](references/review/director-control-retake.md) 确立「前层刚体遮挡层序律」四条硬规（正向声明前景铁条自顶到底贯穿遮挡在主体前方、禁止对大头/带角生物使用 `挤穿/挤出/穿过/探出铁栅`、交互改为“整头留栅内侧＋小体量人手伸入笼内”、特写优先笼内机位或单条栅缝斜拍、资产清除“不容探出整头”否定触发）。
- **自动拦截与单测回归**：在 `scripts/director_contract_lint.py` 新增 `rigid_occlusion_warnings()`，自动拦截大头/巨兽穿越密栅动词及隔栅中近景缺失前景 Z-Order 连续遮挡声明（同时对人手/目光/火星穿过栅缝与笼内机位零误报），并在 `scripts/tests/test_first_principles_upgrades.py` 补全回归单测。

## 2026-11-26 · 第一性原理全栈审计：脚本排雷、规则解耦与实战补全
- **工具链与脚本排雷**：修复 `studio_check.py --beat-plan` 崩溃、`--duration` 未透传预检、`--model` 别名校验及独立 `--asset-registry` 漏检；统一全脚本 `utf-8-sig` 读入；修复 `director_contract_lint.py` 音乐误扫、元语言误杀（`低机位/摄影机位于`与对白内短语）、中文对白拆词与乱序校验、新增中文语速预警与亲属代称预警；修复 `shot_rhythm_lint.py` 过肩前景误判与旁白画外音误杀；增强 `seedance_lint.py` `t2v`/`omni_reference` 参考数硬校验；修复 `asset_basis_lint.py` 否定前缀与 `view_plan` 标题匹配；加固 `proofread_manifest.py` 与 `beat_budget_lint.py`。
- **解除四类规则死锁**：建立 `0s-1s` 定场打板豁免机制（`打板豁免：` / `video_edit` / `video_extension` / 首帧锁图）与 `静默留白豁免`；重构 `S` 场景分层边界（纯环境默认 vs 固定实景灯具 opt-in vs 可移动交互道具）；角色资产模板放开声纹波形 opt-in、非人/无龄与大造型分格布局，补齐 `P-Graphic` 图文道具与载具外 `P` 内 `S` 双态；补全红队审片 9 项真值包与单代理降级路径；清理 `higgsfield-acting.md` 冗余块使其重回体积预算内。
- **模板范本、平台规格与上下游对齐**：对齐 `template-full-performance-example.md`、`template-general-director-2-5.md`、`template-general-director-2-5-examples.md`、`template-action-example.md` 与 `cinematic-directing-craft.md`；在 `model-specs.json` 补全 `reference_limits`；清理全库残余死链与已移除模型/旧档位干扰，并隔离 `seedance-bilingual-json.md`；与上游 `screenplay-studio` 对齐未确认草案暂存、五维鲜活锚（含语言指纹）及反向修订增量协议。
- **高频实战能力补全**：在 `higgsfield-audio.md` / `higgsfield-audio-reference.md` 补全中文语速预算与 6 类特殊人声/戏内音乐语法；新增 [即梦 Seedream 实操指南](references/platform/jimeng-seedream.md) 与 [专项实战场景速查卡](references/director/production-special-scenarios.md)（竖屏 9:16、2D/水墨、战损衍生、载具双态、群演阵营表、闪回梦境、变速蒙太奇与画内屏幕/分屏/跨 Clip 声桥）。

## 2026-11-23 · 三期协同闭环：双层情绪波形、五维角色锚、实测返修闭环与二次轻瘦身
- **上下游全项齐交接**：`screenplay-studio` ⇄ `video-production-studio` 双向打通「主力角色五维鲜活锚（含观众情绪开关）」「全集情绪波形（起承转合 × 1–5 档）」与「独立红队审稿（上游 4 眼 + 下游 5 眼写审分离）」。
- **`0s-1s` 定场打板新规全库统一**：`0s-1s` 统一为粗剪裁切的「主互动全员空间定场打板帧」，同步清理 `quick-single-clip.md`、`template-general-director-2-5.md` 与 `director-compiler.md` 旧文案；`director_contract_lint.py` 消除物件特写误报人脸表情与跨 Clip 拿尾镜比对 `0s-1s` 打板秒两类噪音 WARN。
- **实战闭环补强与二次轻瘦身**：在 `director-control-retake.md` 增补 §6「实测看片高频返修速查」与 §7「实图生成验收与总表回填规程」；将仅被单处引用的旧提示词工程页与模型选型页分别并入 `director-compiler.md` §7 与 `MODEL-SPECS.md`，`higgsfield-shotlist-director.md` 显式标为冷门可选容器。

## 2026-11-23 · 架构二期深度瘦身与两 Skill 契约对齐
- **上下游契约对齐**：`screenplay-studio` ⇄ `video-production-studio` 双向显式对齐 `copyVersion`、`Setpiece Map` 与 `narrative_direction`；清理上游越界术语与口径冲突。
- **旧平台文档收敛**：将 `references/platform/seedance-2-0/` 下 9 份臃肿旧翻译（226 KB）整合为单一差异与实战参考 `seedance-2-0-reference.md`；清理旧提示词工程页过时 I2V/T2V 冗余；堵住平台文档中遗留的已移除图像模型推荐。
- **单一真相源与去法条瘦身**：在 `studio-workflow.md` 设立「全局边界公理」统一收口免责边界；深度去重瘦身 `director-compiler.md`、`narrative-planning.md`、`directorial-shot-design.md`；补齐 6 份高频大文件的页首「本页导航」与 `video-prompt-contract.md` 结构排版。

## 2026-11-22 · 电影级导演工艺升级与防僵化回调
- **导演速览卡**：`template-general-director-2-5.md` 块外展示默认切换为 4 行纯大白话「导演速览」卡（演什么／推什么／观众感受／回看盯点），不再重复堆写通用平台参数。
- **名场面与情绪工艺**：新增 S 级名场面分层四拍工艺、Hero Keyframe 可选路径、特写微表情三拍折返、配角情绪共鸣箱与表演轻重分级；撤掉面部肌群硬配额，将 `3.0–6.0s` 静脸特写回归为可解释复核 WARN（仅 `>6.0s` 纯固定无开口静脸与 `>8.0s` 站桩干聊硬拦截 FAIL）。
- **独立红队审片闭环**：在 `production-checks.md` 建立写审分离的 5 眼红队审片流程与半屏验收卡。

## 2026-11-12 — 2026-11-20 · 核心契约、资产与脚本闭环定型
- **模型聚焦**：视频锁定 Seedance 2.5（默认）/ 2.0 / 2.0 Mini，图像锁定 GPT Image 2 与即梦 Seedream（5.0 Pro / 5.0 Lite / 4.5）；移除其他已停用视频/图像/后期工具。
- **核心契约定型**：确立中文块结构、`[参考资产]` 固定首块且 `@` 资产不复述外观/身高/音色、首秒 `{Hm.}` 定位、末段 `→ 结束：`、单人镜头视线落点、30 秒硬上限与 Clip 边界隔离。
- **双产线与工具链**：确立「全片规划 → 按批双产线（产线 A 资产/布局 ＋ 产线 B 导演执行稿与编译）→ 分层复核」；落地 `studio_check.py` 统一调度 7 个专项 lint 脚本与 SHA-256 覆盖清单，支持多季多集分层与单条快速模式（`quick-single-clip.md`）。
