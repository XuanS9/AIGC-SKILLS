# Higgsfield 音频提示指南（Higgsfield Audio Prompting Guide）

> **本页导航｜常用规则必读：**[声画的叙事规划](#声画的叙事规划narrative-planning-for-sound-and-picture)、[四个音频层](#四个音频层the-four-audio-layers)、[对口型规则](#对口型规则lip-sync-rules)、[常见音频失败与修正](#常见音频失败与修正common-audio-failures-and-fixes)、[何时不写音频](#何时不写音频when-to-skip-audio)。Seedance 2.0 `@Audio1` 条件输入、节拍同步及独立音频工具详见 [音频条件输入与扩展工具库](higgsfield-audio-reference.md)。

## 速查（QUICK FACTS）
*路由辅助：完整规则见链接的章节。*
- 这里的视频音频只覆盖 Seedance 系列（2.5、2.0 / 2.0 Mini；1.5 Pro 已移除），全部是原生联合生成 [→](#哪些模型支持音频which-models-support-audio)
- 每条提示词要考虑的四层：对白 / 音效 / 环境声 / BGM [→](#四个音频层the-four-audio-layers)
- 对口型可靠性：3–8 秒是试验窗口，不是时长规则；嘴部清楚、动作克制有帮助。说话人数取决于模型/模式；各语言的同步词数预算来自实地报告 [→](#对口型规则lip-sync-rules)
- **Seedance 2.0 的 `@Audio1` 是条件输入**：节拍同步、`[AUDIO: Xs]` 脚本块，以及前 15 秒截取陷阱 [→](higgsfield-audio-reference.md#音频作为条件输入seedance-20audio1audio-as-a-conditioning-input--seedance-20-audio1)
- 像图像参考一样给音频参考限定范围：写明要迁移的属性、**不能**迁移的属性，以及被排除的属性改从哪里来 [→](higgsfield-audio-reference.md#给音频参考限定范围说清迁移哪个属性scope-an-audio-reference--say-which-property-rides)
- 多片段组装：一条主音轨 · 切点落在音乐的标点上，绝不切在唱出的元音中间（大特写口型匹配是唯一例外）· 统一颗粒加 LUT 掩盖批次色差 [→](higgsfield-audio-reference.md#按音乐剪辑把分别生成的片段组装到一条音轨上cutting-to-music--assembling-separately-generated-clips-on-one-track)
- **Seed Audio 1.0**（`seed_audio`，独立）= 一次生成整场音频：多人对白 + 音乐 + 音效 + 环境声混好 [→](higgsfield-audio-reference.md#场景音频生成seed-audio-10scene-audio-generation--seed-audio-10)
- 独立音频目录（2026-08-01 快照）：`seed_audio`、`qwen_audio_tts`（新：Qwen 3.0 TTS Flash，表现力指令 + 克隆音色）、`text2speech_v2`（5 个引擎，含 cozy_voice），另有 3 个仅限游戏管线的工具；与视频内联合音频不同 [→](higgsfield-audio-reference.md#独立音频标签页工具目录2026-08-01-快照standalone-audio-tab--tool-catalog-2026-08-01-snapshot)

## 声画的叙事规划（Narrative planning for sound and picture）

写提示、节拍同步、对口型、多片段组装或独立场景音频之前，先应用 [共享叙事规划](narrative-planning.md)。剧情事件、因果、揭晓和状态转变决定阶段；说话的含义、气口、反应、沉默和乐句帮助确定它们的边界。做完这些决定后再估算时长。不预设阶段数、等长阶段，也不在每个节拍上切镜。**阶段不是一次切镜，也不是一个生成片段**：一个镜头或一段连续的音频底可以跨多个阶段，一个阶段在实际模型限制内可以用几个镜头或几次调用。

**完整视频提示词按 [视频提示词契约](../compiler/video-prompt-contract.md) 的块结构交付**，单镜头也一样；块顺序、对白计时行、定位秒、`NO BGM` 与音色规则只在契约和编译模板维护，本页只讲声音设计。先读 [完整演出范本](../compiler/template-full-performance-example.md) 和 [导演模板](../compiler/template-general-director-2-5.md)；按 [统一调用与验收总表](../review/production-checks.md#统一调用与验收总表) 验收。

真实音色/音轨参考的职责按名称写在 `[动作与声音参考]`。`[具体情节]` 各段只描述看得见的说话动作（嘴、气息、姿态）；写进动作描述的台词会被读成行为并演出来（Higgsfield / Dreamina 规则）。演绎跟随场景；提供的音频参考保持其实际职责和绑定。文字本身不能证明口型同步。尾声计入最后一个计时节拍。

跨片段的波形和混音属于后期：在可复制的提示词之外记录预定的接点，然后检查实际剪辑。单个片段的文字控制不了整部片的声音底。四个音频层仍是规划辅助，不是四个额外的输出栏目。

明确的精简请求、局部编辑、纯音频任务（audio-only tasks）和有硬限制/原生格式的提交，保留它们相关的内联提示、Audio 字段、`[AUDIO: Xs]`、广播剧、TTS、变声或翻译格式。完整视频工作从完整演出稿编译，不把重复的长稿硬塞进要求的原生格式。不给独立音频加视觉指令或视频标题。

编辑、翻译和变声时保留源时间码和时长，除非明确要求改时间；新的演绎对齐已有的时间窗口。唯一来源的音轨保留其内部时间。延伸时，在接点继承音色、声学环境、响度、乐句/音素相位，以及画面上的姿势、动作相位/方向/速度、构图和光。向前延伸从源的结尾开始；反向延伸结束在**源的首帧与音频状态**。只有新素材获得新预算。转场、停顿和最后的停留/衰减都计入总长。多个片段时，区分源时间码、成片时间线和片段内时间码；重叠/交叉淡化在最终剪辑里只计一次；独立生成的镜头的提示词无法强制这种连续性。Seedance 2.0 的 15 秒参考/截取限制和各 Seedance 模型的实际限制（见下文）保持不变；它们都不决定叙事阶段的长度。

## 哪些模型支持音频？（Which Models Support Audio?）

| 模型 | 音频类型 | 对白 | 音效 | 环境声 | BGM | 对口型 |
|-------|-----------|----------|-----|---------|-----|----------|
| Seedance 2.5 | 原生联合 | ✅ | ✅ | ✅ | ✅ | ✅ 多语言 |
| Seedance 2.0 | 原生联合 | ✅ | ✅ | ✅ | ✅ | ✅ 多语言 |
| 在所选模式下确认没有原生音频的模型 | ❌ | — | — | — | — | — |

**“原生联合”**指音频和视频在一次生成中同时产生，而不是之后叠上去。这能在不做后期的情况下得到自然的同步。

所选模式下原生音频失败时，用外部工具在后期加音频。这张表不完整；没列出的模型不自动等于没有音频能力。下面的能力和上传限制适用于指明的模型、模式、平台和日期来源。输入格式与输出格式分开；不要把某个平台的 MP3 限制推广到 Seed Audio、TTS 或其他 Seedance 版本。

---

## 四个音频层（The Four Audio Layers）

每条带音频的提示词都要考虑四层。不是每条都需要四层全写，但知道该写哪几层，能给模型清楚的方向。

### 1. 对白：角色说什么（Dialogue — What characters say）

台词用引号括起来。明确写出谁说、什么语气、什么语言。工作室格式里，台词写在 `[声音]` 的计时行里，用 `{}`。

```
She says: "We need to leave. Now."
He whispers: "Not yet."
```

**最佳实践：**
- 对白保持聚焦：每个镜头每个角色 1–2 句是短镜头示例；保留完整的含义和已批准的台词，再为演绎和反应留时间
- 写明情绪语气：“says urgently”“whispers”“shouts across the room”
- 非英语：写明语言和方言 → `She speaks in Cantonese: "走啦"`
- Seedance 2.5 / 2.0 支持多语言原生对白（具体语种效果以当前平台实测为准）

#### 声腔心理细节与声意反差（高光对白提质）
摊牌或情绪高光句写入 `[声音]` 计时行状态（不改原句）：**声意反差**（客套轻笑压低说出狠话，或决绝台词放成耳语）、**生理破绽**（平直声线尾音漏哑发颤，或语中骤断吞咽再吐出）、**气息先行**（开口前克制吸气、鼻息冷哼或短叹）。

#### 特殊发声与人声通道速查（工作室 `[声音]` / `声音：<>` 分流）
| 类型 | 写法与通道归属 | 关键规则 |
|---|---|---|
| **非语言发声**（喘息/笑/哭/呐喊/兽吼） | 写进段内 `声音：<短促抽气，低哑笑声>` | 只写物理声态，不写“男声/女声/人声”或塞进 `{}` 破坏对白真值 |
| **旁白 / 画外音（VO/OS）** | `[声音]` 标 `旁白/画外<名>` | 画面内人物无须张口；镜头拍风景/反应时不触发站桩干聊 |
| **内心独白（Inner Monologue）** | `[声音]` 标 `内心独白<名>（画内闭唇无口型）` | 对应段 `演出：` 必写嘴唇紧闭/微抿，防止模型强行对口型 |
| **电话 / 对讲 / 广播滤波声** | `[声音]` 标 `电话滤波声<名>` 或 `对讲失真声<名>` | 写明单声道滤波与电流底噪，区分现场直达声 |
| **重叠抢话 / 多人齐喊** | 重叠行时间窗交叠并标 `（打断/压尾）`；齐喊标 `众人齐声` | 画面只让 1–2 张主脸露嘴或用远景，防多人串嘴 |
| **戏内清唱 / 乐器演奏** | `[声音]` 写 `(戏内清唱/吉他演奏：…)` | 属于画内实景声源，**可与 `NO BGM。` 共存**（非戏内配乐仍互斥） |

完整示例如电话滤波、内心独白与戏内清唱见 [音频扩展库](higgsfield-audio-reference.md#特殊发声与人声通道范例)。

### 2. 音效：与动作绑定的具体声音事件（SFX — Specific sound events tied to action）

在声音发生的那一刻描述它。把音效绑到可见的动作上。

```
The glass shatters on the floor — sharp crack, then settling tinkle.
Footsteps on wet concrete — splashing, rhythmic.
A door slams shut — heavy metal, echoing.
```

**最佳实践：**
- 把音效绑到引起它的动作上；每个节拍一句简洁描述是为了清楚的经验法则，不是配额，也不要求每个阶段都加声音
- 少用拟声词：描述性短语比“BANG”或“CRASH”效果好
- 时机绑定到动作：“as she sets the cup down”；已指定时间时，保留源时间码或原生 `[AUDIO: Xs]` 标记，同时写上因果线索

### 3. 环境声：背景声景（Ambient — Background soundscape）

设定声学环境。这是连续的声音底。

```
Ambient: quiet café murmur, espresso machine, rain against windows.
Ambient: forest at night — crickets, distant owl, gentle wind through leaves.
Ambient: busy intersection — traffic, horns, construction in the distance.
```

**最佳实践：**
- 从几个不同的环境元素开始（例如 2–3 个）；优先清晰可辨，不要把数量当上限，也不要为凑数加声音
- 描述*空间*的声学：“reverberant church hall”“tight car interior”
- 用沉默对比声音制造冲击：“Dead silence. Then — a single footstep.”

### 4. BGM：背景音乐情绪（BGM — Background music mood）

不写歌名或艺人名（内容过滤）。描述音乐的质感。本工作室默认 `NO BGM`，只有用户要求音乐时才写。

```
BGM: slow piano, minor key, melancholic.
BGM: tense orchestral build — low strings, rising.
BGM: lo-fi hip-hop beat, warm vinyl crackle, relaxed.
```

**最佳实践：**
- 描述配器、速度、情绪，而不只是题材标签
- “Tense strings, building”比“suspenseful music”效果好
- 写明音乐何时进入/退出：“Piano enters at the midpoint, builds to the end”
- 卡节拍的内容：“Cuts match the downbeat”或“Movement peaks on the drop”

### 压制音乐：`NO BGM` 是规格，`no music` 是偏好（Suppressing music — `NO BGM` is a spec, `no music` is a preference）

`[DEMO — Joey cinema-director-v3, 2026-08-16]` `[UNPROVEN HERE]` 一段内容必须没有配乐时，措辞很重要。**`no music` 读起来是一个弱的风格偏好**，会输给模型“生成视频底下要有一层音乐”的强先验。**`NO BGM` 读起来是制作术语**，是硬规格，应该这样写。第一次使用时展开一次，让缩写不产生歧义，之后就让它沿用。

**先写正向，再写否定。**先说音频*是*什么，再说它不是什么：与表面和材质绑定的画内声源，加上房间底噪。一句里只有压制、没有任何正向内容，就是让模型自己决定“安静”听起来是什么样，而它会选择一层铺底。

```
Audio: diegetic sound only — footsteps on wet stone, fabric shift, breath, room tone.
NO BGM — no background music.
```

**每个独立生成的镜头，默认在该镜头的音频字段写 NO BGM。**一次包含多个阶段的生成里，只写一次（工作室格式：`[声音]` 末尾）。各段只描述允许的声音事件。`NO BGM` 排除的是配乐，不是所有声音。要求原生短提示词时，把这条策略放进它的音频字段。这是演示用的措辞，不是通用保证；所选模式需要时，用正向的声源/混音措辞。

> **列举要小心：这和关于否定的内部规则相抵触。**`negative-constraints.md` 和本仓库的站位参考规则都认为，**在否定下点名一样东西，等于还是把这个 token 送了进去**，可能反而引出你要拒绝的输出。原资料里那串长清单（score、soundtrack、instrumental、underscore、ambient pad、drone、tone bed、swell、sting、humming、whistling、lyrics）是它对一个真实失败的回答：裸否定会让模型补上一层“环境质感”、并认为指令已被满足；但这只是一个实践者的修法，**这里没有测量过**。默认用上面的短写法；只有短写法已经在眼前这个镜头上失败时，才用完整的列举，并预期列举本身会带来一些引导风险。

**应用附加音轨锁定之前，先区分参考的用途。**光是附上一个素材，并不会让它的声音成为输出。把每个音频/视频参考归类为：保留的原始音轨、视觉节奏驱动、表演属性参考，或音色身份参考。写明它是否可听，以及允许哪些生成层。只用作镜头/画面参考的视频不提供它的音轨。一个参考可以有明确相容的多个职责；可听的音乐层加新对白是混音，不是唯一来源锁定。

**附加音轨锁定只在任务指定该音轨为唯一且完整的音轨时适用。**保留其内部时间；不要给对口型的镜头强加新的逐拍说话窗口。仅限这种模式：

```
AUDIO: the attached clip @Video1 is the sole and complete soundtrack for this
sequence, preserved with all existing speech, music, and sounds at their original
times. Generate no additional audio.
```

**“听不见的音轨”技巧**让身体跟着混音里没有的音乐表演，适合配乐后期再加的情况：写明音轨听不见，然后描述对着它的表演（*“singing roughly in time to the unheard 87 BPM beat”*），加上确实能听到的画内声音层。

---

## 音频提示词结构（Audio Prompt Structure）

完整视频提示词按工作室块结构映射：参考职责写在 `[参考资产]` / `[动作与声音参考]`，计时对白与声场底噪写在 `[声音]`，接触音效写在各段 `声音：<>`，稳定身份写在 `[保持一致]`。仅在短格式或纯音频任务中采用简式内联句或 `Audio:` 分块（示例见 [音频扩展库](higgsfield-audio-reference.md)）。

---

## 对口型规则（Lip-Sync Rules）

对口型是最容易失败的音频功能。下面的构图和短窗口做法是可靠性经验，不是阶段长度规则，也不是模型时长限制。保留源台词和完整的短语；只有能干净衔接、不截断也不重新定时台词时，才用更短的生成覆盖：

> **台词*周围*的面部表演**（勉强的笑、漏出来的恐惧、说话时的混合情绪）由每个节拍的 FACS 动作单元代码单独驱动。让对口型负责音素；为表演安排眉、眼、脸颊的 AU。见 `higgsfield-facs.md` § Dialogue & Monologue Facial Acting。

### 要做（Do）：
- 3–8 秒是对白镜头准确度的经验最佳区间，不是必须的段长；让实际的说话和反应决定窗口
- 用中近景或更近的构图：模型需要清楚看到嘴
- 单脸模式或说话人路由不可靠时，隔离出一张说话的脸；支持多说话人的模式改用明确的说话人归属
- `locked-off static camera` 或 `slow Dolly In` 是有用的可靠性基线；所选模式和表演支持时，保留其他运镜
- 如果说话时的头部动作（`nodding`、`turning head`）导致不同步，减少这些竞争线索；保留有动机的眼、眉、脸颊反应和听者行为

### 不要做（Don't）：
- 不要在同一条提示词里把对白和剧烈的头部动作放在一起
- Seedance 2.0 的 15 秒对白镜头同步可能比短镜头弱；测试需要的表演，而不是自动在 8 秒处拆开。其他模型保留各自的时长限制
- 唯一来源的语音录音，去掉额外生成音频的请求。原生对白配音效/环境声/音乐时，优先保证可懂度，只在需要时简化竞争层；它们的存在不是通用的对口型禁令
- 原指南报告其 Seedance 2.0 上传路径上非 MP3 文件失败；见 § Seedance 2.0 下限定范围的格式说明，这不是对所有模型/平台的格式禁令

### 多角色对白的变通（Multi-character dialogue workaround）：
说话人路由取决于 Seedance 模型和模式。Seed Audio 支持多个可听的说话人，但不生成嘴。不要把某条路径的限制变成所有模型的禁令。所选视频模式缺少多说话人口型，或镜头的说话人归属失败时：
1. 每个角色用自己的音频片段单独生成
2. 在 CapCut/Premiere 里用画中画加线性蒙版（15% 羽化）合成
3. 需要时用生成的听者反应；只有表演需要静止时，静态听者画面才是一个可选的合成捷径

### 各语言的对白同步预算（Per-language dialogue-sync budgets）[FIELD — community, seedance-2.0 repo v6.6.0]

约 15 秒的视频内 Seedance 对白片段里，实地观察到的**可靠对口型**词数预算：不是官方限制，也不等于模型能*念*出多少词。**声学预算 ≠ 可靠同步预算**：模型很乐意说出比它能和嘴对上的更多的词。

| 语言 | 可靠同步预算（约 15 秒片段） | 备注 |
|----------|----------------------------------|-------|
| 英语 | 约 16–20 词（每句 5–10 词） | 西方语言里最强 |
| 普通话 | 约 4.5–5 字/秒（15 秒约 55–68 字，含气口停顿） | 中文原生口型最强；超速会抢拍吞字 |
| 俄语 | 约 10–15 词 | 弱，保守预算 |
| 日语 / 韩语 | 测试不足 | 还没有可靠的实地数字 |

跨语言的计量单位：**“一句短句 ≈ 一口气。”**按一口气长的句子写对白，数气口而不是数秒。

### 音色参考对口型路径（Voice-reference lip-sync path）[FIELD — community, seedance-2.0 repo v6.6.0]

在接受语音参考的平台上，附上的**已获授权的录音会直接驱动对口型**：模型把嘴对齐你的录音，而不是先合成一个声音。这是实地报告中**非英语对白**最可靠的路径（它绕开了上面较弱语言的同步预算）。**涉及权利：**只用你有明确权利的录音；未经授权克隆或抓取的录音不在此列。[音频条件输入与扩展工具库](higgsfield-audio-reference.md#独立音频标签页工具目录2026-08-01-快照standalone-audio-tab--tool-catalog-2026-08-01-snapshot) 中的独立 TTS 路径仍可使用受支持的、经授权的克隆音色。

---


## 按模型看音频：哪里效果最好（Audio by Model — What Works Best Where）

### Seedance 2.5
- 工作室默认视频模型，支持原生联合音频与多语言对白（规格见 `MODEL-SPECS.md`；1.5 Pro 已移除）
- 情绪语气与参考范围仍遵循上文规则与工作室 `[声音]` 计时行格式

### Seedance 2.0
- 把 MP3 音频作为 @Audio 参考上传（计入 12 素材规则）
- **原流程的格式报告：**原音频指南把它的 Seedance 2.0 上传路径描述为只接受 MP3，并报告 WAV/AAC/OGG/FLAC 静默失败。它的具体平台没有指明；这不是对每个 Seedance 2.0 API/界面都已核实的限制。用所选平台支持的输入格式；MP3 是原流程的备选。
- 原流程的限制：每段最长 15 秒，3 个音频文件，每个 10MB；**≥256kbps** 是它的节拍同步质量建议
- **测得的执行边界** `[EMPIRICAL — third-party, China Ark lane, 2026-08]`：单段时长在 **1.8–15.2 秒**之间执行，并且**所有附加片段的总长也上限为 ≤15.2 秒**：三段各自合法的 6 秒片段会被拒绝（捕获到 400 错误）。这是第三方在 China Ark 通道上测的；Higgsfield 自己代理的执行**未经核实**：多段附件失败时，先怀疑这个总长上限。
- 时间码锚定（音频即输出）：`"Audio @Audio1 plays exactly as uploaded from 0s to end. Do not modify."` 唯一来源的音轨，去掉额外生成对白、环境声/音效/音乐的请求。视觉驱动、表演参考和有意混音的用法保留它们明确允许的声音层。
- **`@Audio1` 也是视觉驱动**：节拍同步、`[AUDIO: Xs]` 脚本块和前 15 秒截取陷阱见 [音频条件输入与扩展工具库](higgsfield-audio-reference.md#音频作为条件输入seedance-20audio1audio-as-a-conditioning-input--seedance-20-audio1)。

> **只用画内声音是可选的混音策略**，适用于配乐要在后期加、或生成的音乐底干扰了对白的情况。在那种流程里，描述物理声源：脚步、布料、呼吸、房间底噪、天气和人群反应。它不覆盖要求的原生 BGM、演唱、音乐表演、节拍同步的条件输入，或有意的参考加对白混音。唯一来源锁定只允许附加的音轨；只用画内声音的生成允许新的场景声音。按用途选策略，并在完整稿里只写一次（工作室格式：`[声音]`）。

## 常见音频失败与修正（Common Audio Failures and Fixes）

| 问题 | 原因 | 修正 |
|---------|-------|-----|
| 口型完全对不上 | 演绎太长/太复杂，或头部动作和同步争抢 | 去掉点头/转头词；合适时测试一段完整的较短短语，保留源时间和已批准的对白 |
| 模型替换了本该保留的音轨 | 生成层可能与预定的源锁定冲突 | 确认参考用途；用时间码锚定原音轨。只有唯一来源输出才去掉新增层的请求；需要时在后期精确保留音轨 |
| 对白完全消失 | 可能是原指南 Seedance 2.0 路径上不支持的上传格式，或输出/路由设置 | 检查所选平台接受的输入和音频设置；在那条报告过的路径上试 128–320kbps 的 MP3 |
| 音效盖过对白 | 声音线索或混音电平相互竞争 | 降低或简化竞争的音效，优先对白；没有固定的音效配额 |
| 声音听起来像机器人 | 情绪线索平淡 | 加情绪指引：“says warmly”“whispers with urgency” |
| 背景音乐太响 | 混音优先级不清楚 | 设定对白优先于音乐，在 `[声音]`（或原生 Audio 字段）里降低 BGM；局部电平变化写在对应事件处 |

---

## 何时不写音频（When to Skip Audio）

不是每条提示词都需要音频指引。以下情况不写音频提示：
- 所选 Seedance 模式关闭了原生音频
- 内容纯视觉（产品美图、抽象运动、风景）
- 音频完全在后期加；画面仍依赖那段音频时，保留视觉节奏/表演的条件输入和时间提示
- 明确的短格式提交里，可选的声音提示可以让位给必要的视觉指引；200 词软上限不会去掉必需的音频，也不会缩短完整稿

---

> **约束：**音频相关的瑕疵（口型不同步、背景音乐盖过对白、音效盖过对白）及其预防措辞，见 `negative-constraints.md` 的 Temporal/Consistency Artifacts 部分。在这里确立的范围内应用它的音频行：3–8 秒是可靠性试验，MP3 失败是原路径的报告，去掉额外层服务于唯一来源保留。这些行不覆盖参考用途、已批准的时间、原生多说话人支持或工作室块结构交付。

---

## 相关模块（Related modules）
- `higgsfield-audio-reference.md`：Seedance 2.0 `@Audio1` 条件输入、节拍同步、声腔反差与特殊发声范例、独立后期音频工具库
- `seedance-2-0-reference.md`：2.0 素材变换中的台词同步运镜与源说话音轨保留
- `MODEL-SPECS.md`：原生音频支持与选型决策树
- `higgsfield-troubleshoot.md`：音频失败诊断
