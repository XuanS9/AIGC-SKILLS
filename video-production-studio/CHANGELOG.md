# 更新日志（video-production-studio）

本文件记录核心架构演进里程碑；具体现行规则以 `SKILL.md` 及 `references/` 下各唯一负责模块为准。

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
