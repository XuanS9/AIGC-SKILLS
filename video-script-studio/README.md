# 视频制作工作流

用户提供剧本，使用 **video-script-studio 总入口**完成整套文字制作；内部四个专业 Skill 协同，后续修改按依赖局部回查，不需要用户在五个入口间切换。

## 包结构

```text
video-script-studio/
  SKILL.md                         # 总控入口
  workflow-spec.json               # 阶段/变更路由与规则责任映射
  skills/
    video-asset-designer/SKILL.md
    video-shot-director/SKILL.md
    seedance-prompt-compiler/SKILL.md
    video-production-reviewer/SKILL.md
  references/                      # 共享详规，按责任分目录，只维护一份
    core/                          # 总控：工作流、推进与授权、项目记录、读取路由
    asset/                         # 美术：资产依据/总表、空间布局、画风、角色交付模板
    director/                      # 导演：节拍预算、叙事、分镜、表演、摄影、声音、动作
    compiler/                      # 编译：视频契约、导演编译、块结构模板、提示词工程
    review/                        # 质检：验收与复查、返工诊断、故障排查
    platform/                      # 平台与模型规格（seedance-2-5/ 当前默认，seedance-2-0/ 仅指定时）
    templates/                     # 按需范例：genre/ 题材、technique/ 技法、worksheets/ 工作表
    path-map.json                  # 2026-11-12 目录重组的旧路径→新路径对照
  scripts/                         # 原检查工具与工作流调度建议工具
```

文件名在 `references/` 内唯一，重组只改目录不改文件名；外部记录引用旧的 `references/<文件名>` 时按 `path-map.json` 换算。

四个专业 Skill 可被总控调用，也可用于后续专项修改；它们**逻辑独立、共享包依赖**，不能只复制一个子目录后宣称可离线独立安装。所有相对链接以当前文件为基准，工具以包根目录为基准。原参考、脚本与项目命名保留，不迁移具体项目。

## 加载与运行

- 保持整个包目录结构。正常用户入口只用根 `SKILL.md`；同一助手按阶段读取专业 `SKILL.md` 即可，不必注册五个Agent。
- 支持递归发现或显式Skill路径的运行器，可按实际机制加载根入口及上述四个子入口；只扫描一级的运行器需显式加入四个路径。是否发现/注册必须以运行器实际结果为准，本文档不代表已安装或已启用。
- 若不支持动态读取专业入口，不能声称已调度；应提供这些路径供运行器加载。拆分本身不带平台生成权限或后台自动执行能力。
- 未修改运行器配置；本包的结构/路由测试不证明模型实际执行了全部步骤，需要真实项目运行验证。

文本转换链统一为 **剧本 → 导演执行稿（含预演校对）→ 视频提示词**。设计、文字预演、修复与定稿均在directing内完成，校对是导演稿的完成标准，不新增阶段、另一份稿件或用户确认点；详见[导演执行稿](references/director/directorial-shot-design.md#导演执行稿含预演校对)。完整工作流的规划、美术和最终质检仍保留。

## 使用方式

完整制作：

> 这是剧本，请完成整套制作资料，按授权连续推进。保持剧情与对白，缺关键信息再问我。

后续修改：

> 修改第1-2条的运镜，其他剧情不变；检查受影响的提示词和前后接缝。

明确逐阶段停等：

> 先给样本，每阶段等我确认后再展开。

总控先继承项目范围/版本/授权，再按“全片规划一次 → 每批美术→导演→编译（含本批自检）→ 全片质检 → 交付”推进，上游问题按退回边带新版本回到责任阶段；按场景分批是内部组织，不默认让用户每批说继续。外部生成、上传、绑定、付费与发布仍按工具、输入和授权执行，文字交付不等于成片完成。

## 规则入口

- [总控](SKILL.md)
- [完整工作流、交接与局部影响](references/core/studio-workflow.md)
- [推进模式、授权与阶段样本](references/core/sample-approval.md)
- [最小加载与规则归属（唯一触发表：读什么＋要什么证据）](references/core/load-map.md)
- [视频契约与默认值](references/compiler/video-prompt-contract.md)
- [项目记录与版本](references/core/project-workspace.md)
- [当前文件与归档纪律](references/core/project-workspace.md#当前文件与归档纪律)：唯一导航、当前进度只维护一处、活动正文就地更新、失效证据归档、迁移后复验；按需建目录，不批量整理未授权项目
- [多季多集：共享与独立文件](references/core/project-workspace.md#多季多集共享与独立文件)：系列/季共享与单集独立、共享设计引用版本、单集状态不改基础资产、完整季集ID与修改影响回查；现有项目仅按授权迁移
- [检查工具和分层验收](references/review/production-checks.md)

## 本地检查

包根目录运行，示例路径换成实际项目路径：

```bash
python3 scripts/workflow_router.py --check
python3 scripts/workflow_router.py --action full
python3 scripts/workflow_router.py --action revise --change appearance --scope C01
python3 scripts/workflow_router.py --action revise --change prompt --scope 1-2
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
```

调度工具只检查结构（含每批循环 `batch_loop` 与退回边 `return_edges`）并输出阶段建议，不写项目、不执行Skill、不生成图/视频、不自动判定具体条目是否需要重写。所有阶段通过仍须真实读取/写作/检查证据。模型规格快照与既有检查器保持原有能力边界。
