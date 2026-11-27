# 音频条件输入与扩展工具参考库

> 本文件为 [音频与声景指南](higgsfield-audio.md) 的扩展参考库，仅在使用 Seedance 2.0 `@Audio1` 条件输入、节拍同步、或了解独立后期音频工具（2026-08-01 快照，独立音频规格已按工作室决议移出当前视频模型表）时按需查阅。

## 音频作为条件输入：Seedance 2.0（`@Audio1`）（Audio as a Conditioning Input — Seedance 2.0 (`@Audio1`)）

Seedance 2.0 最被低估的能力：上传的音频文件是**条件输入**，不只是输出音轨。模型规格把 `audio` 和 `image` / `video` 并列为参考媒体职责，而 `generate_audio`（原生声音输出）被记录为*独立于音频参考媒体*：也就是说，上传的文件约束的是**生成**，片段是否另外生成声音是另一个开关。

这意味着 `@Audio1` 有下面**三种不同用法**。先声明它的用途和可听输出策略；只有明确时才组合相容的用法。音色身份也可以单独限定范围（§ Voice-reference lip-sync 和 § Scope an audio reference）。

| 用法 | `@Audio1` 做什么 | 提示纪律 |
|-----|---------------------|-------------------|
| **音频即输出** | 要求把上传的音轨原样作为片段音轨 | 用时间码锚定（`plays exactly as uploaded from 0s to end`）。**唯一来源**的音轨，去掉额外生成层的请求。预定混音时，点名保留的层和允许的新增；精确保留可能需要后期组装。 |
| **音频即驱动（节拍同步）** | 驱动**画面**：切镜时机、摄影机加速、动作节奏、能量峰值 | 明确写出音频→画面的映射（下文）。片段仍可以生成声音，或把 `generate_audio` 设为 false 只要画面。 |
| **音频即表演** | 画面里的角色**表演**这条音轨：哼唱、唱、跟着演奏、随之运动，踩准实际的音符 | 把它限定到你要的那一个属性（§ Scope an audio reference，下文）。不限定的话，它还会借出它的声音。 |

> **为什么有效（作者的模型：经验性的，不在官方规格里）：**推理运动和节奏的时间分支会读取声音的结构（节拍位置、动态轮廓、音色质感、歌曲段落），并把它映射成视觉节奏。把机制当作工作模型；把能力（音频参考职责）当作已确认。

### 给音频参考限定范围：说清迁移哪个属性（Scope an audio reference — say which property rides）

这套方法里每个*图像*参考都是双向限定的：它锁定什么，以及什么必须忽略（“ignore the sheet's grey background”“not its camera vantage”）。**音频参考一直没有对应的词汇，而它们出于同样的原因需要它**：一个声音文件同时带着好几个属性，不限定的参考会把它们全部借出去。

说明这一点的案例 [DEMO — Higgsfield "AI Love Stories" tutorial, 2026-08]：一个角色要在镜头前哼一段特定的曲调。没有参考时，模型**每次都编一段不同的旋律**：无参考对照组的报告结果是跑调、没节奏的表演。附上一段这首曲子的语音备忘后，第一次就踩准了音符。

但那段备忘是别人的声音，而角色有他自己的声音。所以参考**用文字限定了范围**：

```
@Audio1 is the reference for the HUMMED LINE only. Take from it ONLY the
melody: the exact notes, pitches and intervals, the tempo, the phrasing and
the rhythmic pause — note for note, beat for beat, nothing improvised. Do NOT
copy the voice, timbre or vocal identity heard in the recording — he hums in
his OWN natural speaking voice, the same voice he speaks his lines with. All
spoken dialogue is performed as scripted below, not taken from any audio.
```

**归纳出的模式有三部分，第三部分最常被跳过：**

1. **点名要迁移的属性**，越窄越好：音符、音高和音程；速度和乐句；节奏上的停顿。而不是“这首歌”。
2. **明确点名不能迁移的东西**：嗓音、音色、声音身份。声音文件既带着一段表演，也带着一个表演者。
3. **说明被排除的属性改从哪里来**：“他自己自然说话的声音，和他说台词用的是同一个”。只被告知不要做什么的参考，会让模型自己挑，而它会挑参考。

同样的三部分形式也适用于其他音频属性：

| 迁移 | 排除 | 改从哪里来 |
|---|---|---|
| 旋律、速度、乐句 | 嗓音、音色、身份 | 角色自己的说话声 |
| 节奏和重音型 | 配器、调性 | 场景自己的画内声音 |
| 情绪轮廓、动态 | 歌词/话语 | 剧本里的对白 |

**范围说明。**参考音轨是否变成说出的输出，因模型线而异：见 § Audio by Model。上面的限定词汇讲的是哪个*属性*迁移，要和该模型线对附加音轨的处理一起读，而不是替代它。

**权利：**上面那段备忘是本人为此专门录的。与音色参考对口型路径同样的约束：只用你有明确权利的录音。

[UNPROVEN HERE]：一个制作，一个属性（旋律）。*机制*已经确认（音频是参考媒体职责）；这里没有证实的是文字限定能把它引导到什么程度。用任何你拥有的曲子都能便宜地测试。

### 节拍同步：音频为画面编舞（Beat sync — the audio choreographs the visuals）

把一个 MP3 作为 `@Audio1` 上传，然后把音频特征映射到视觉元素。覆盖**节奏来源 / 哪个视觉元素响应 / 能量怎样映射到弧线**。下面的三句写法是示例，不是最少句数或阶段数：

```
Use @Audio1 as the rhythmic foundation. Sync camera transitions to the beat
positions. Visual energy builds with the audio crescendo and peaks at the drop.
```

你可以**把不同的视觉元素分配给不同的音频特征**，像混音一样混合音频到画面的映射：

```
@Audio1 drives the visual rhythm. Camera cuts land on the downbeats. Subject
movement accelerates into the build, holds at the peak, releases on the drop.
Colour temperature shifts warmer with the crescendo.
```

镜头 ← 节拍位置。运动 ← 动态轮廓。色彩 ← 整体能量弧线。这些映射适用于要求卡节拍的工作。挑选支持故事的、有音乐意义的提示点；一个节拍不必触发切镜，一个乐句也不必等于一个阶段。保留附加表演的时间，而不是把它硬塞进等长的时间区间。

它**可以和其他参考叠加**：角色来自 `@Image1`，镜头风格来自 `@Video1`，节奏来自 `@Audio1`，一起处理：

```
@Image1 as character reference. Follow @Video1 camera-movement style. @Audio1 as
rhythmic foundation — sync all camera transitions to the beat positions.
Character movement should pulse with the music.
```

**唯一的约束：**`@Video1` 的镜头风格和 `@Audio1` 的节奏必须**在时间上相容**。从视频参考里拿来的缓慢连续推轨对上一首 EDM，会给时间分支发出相互冲突的指令：和混用风格冲突的参考*图像*是同一类失败。挑能共存的参考。（与 `seedance-2-0-reference.md` § Reference Roles → Load-Bearing Rule 是同一原则：参考各守其道。）

### 按音乐剪辑：把分别生成的片段组装到一条音轨上（Cutting to music — assembling separately-generated clips on one track）

非音乐类场景，剪辑师可以让环境声和音效尾巴跨过切点。把这一点记为后期交接，而不是一条让某个生成镜头能读到上一个镜头声音的指令。每个独立镜头的提示词只写它自己的可听声源；匹配和交叉淡化在生成之后完成。

`[EMPIRICAL — third-party skill corpus, re-derived; cross-model editing craft]` 节拍同步管的是片段*内部*发生什么；下面这几条管的是片段落上去的时间线：

- **连续性是剪辑决定。**如果组装好的影片需要不间断的天气声或房间底噪，就在后期混一层统一的声音底，并让音效尾巴过渡。单条生成的提示词无法保证跨镜头的同一声音。
- **音乐是可选的，镜头里默认关闭。**用户明确想要配乐时，在后期规划一条主音乐轨；不要在每个镜头里生成新的配乐。要求的音乐轨里的切点，比画面切点更先被听到。
- **切点落在音乐的标点上**：一次换气、一个歌词停顿、一下军鼓、drop。绝不在唱出的元音中间硬切，除非接进来的是一个口型延续这个元音的大特写：嘴唇的连续是*剪辑*约束，不只是提示词约束。
- **有意识地掩盖批次色差。**分开生成的片段调色永远不会完全一致。在整条时间线上统一做一次细颗粒加一个 LUT，作为刻意的收尾步骤，能藏住否则会被读成连续性错误的片段间色差。

### `[AUDIO: Xs]` 脚本块：只靠文字生成对白 + 音效 + 口型（The `[AUDIO: Xs]` script block — dialogue + SFX + lip-sync from text alone）

不需要麦克风，不需要录音。写在**提示词文字里**的带时间码的脚本能生成人声、音效和口型。引号里的文字 → 带自动口型的说话；物理描述 → 音效。每个标记是片段里的一个时间码：

```
[AUDIO: 0s] heavy footsteps on concrete, echoing in a corridor
[AUDIO: 2s] door bursting open, impact bang
[AUDIO: 3s] character says "Nobody move"
[AUDIO: 5s] tense silence, distant traffic
[AUDIO: 7s] character says "Put it down. Slowly."
[AUDIO: 9s] object placed on table, soft thud
```

模型**先生成声音**，再把面部运动映射到波形上，所以口型质量主要取决于你把对白写得多准确。**准确的引用文字胜过意译。**它跨语言有效（用西班牙语/日语/法语写台词 → 生成该语言的说话和音素级口型）。

它遵循和上面 § Lip-Sync Rules 一样的物理规则：一个强的 `@Image1` 角色参考提供一致的嘴部结构来做动画，**近景胜过远景**（小脸的像素太少，无法同步）。3–8 秒的准确度窗口是单条对白镜头有用的测试示例；它不能截断句子，也不能覆盖源时间。

所选模式支持预定的混音时，它**可以和节拍同步在一次生成里组合**：上传的音乐作为节奏基础和可听的背景层，脚本块作为新的前景对白/音效。这不是唯一来源锁定。如果生成改变了原始音轨，就在后期做精确保留。例子：

```
@Audio1 as background music. Sync camera transitions to the beats.
[AUDIO: 0s] music from @Audio1 begins
[AUDIO: 3s] character says "This changes everything"
[AUDIO: 5s] sharp breath — beat drop hits simultaneously
[AUDIO: 8s] character says "Let's go"
```

工作室块结构里，对白不用 `[AUDIO: Xs]`，而写成 `[声音]` 的计时行；`[AUDIO: Xs]` 只用于明确选择的原生/短格式流程。

### 15 秒截取问题：挑窗口，别上传整首（The 15-second extraction problem — pick the window, don't upload the track）

对 **Seedance 2.0**，音频参考限制是 **15 秒，而模型取你上传内容的前 15 秒**。丢进一首 3 分钟的曲子，你几乎总是喂给它**前奏**：能量低，常常是氛围性的，没有节奏推动。时间分支没有东西可映射。

要求一段能量上升的卡节拍段落时，**铺垫 → drop** 的窗口是一个有用的例子：它的动态梯度可以驱动视觉能量。它不是必须的弧线，也不是必须的 15 秒阶段。稳定的律动、持续的氛围、沉默或一句完整的台词，可能更服务实际的叙事。在输入限制内挑选相关的窗口，不切碎含义，也不编造渐强。

铺垫/drop 窗口位置的例子：

- 预副歌进入副歌
- 器乐铺垫进入 drop（EDM、电子、嘻哈）
- 主歌高潮进入桥段
- 前奏最后 15 秒冲进第一个 hook

**上传之前精确截出那一段。**原流程建议节拍检测用 **≥256kbps** 的 MP3；这是对那条路径的质量建议，不是通用的接受格式或最低码率要求。不要上传整首然后碰运气：挑窗口、剪下来、上传。（把流程反过来，先音频、再围绕它构建画面，会在结构层面而不是细微处改变输出。）

---

## 场景音频生成：Seed Audio 1.0（Scene-Audio Generation — Seed Audio 1.0）

独立于上面的视频内联合音频：**Seed Audio 1.0**（字节跳动，2026-06-23 在 FORCE 大会发布）是一个独立的**一次生成整场音频的生成器**。一次生成就产出多人对白 + 音乐 + 音效 + 环境声，已经混好：是一场广播剧，而不是一条单人声轨。用它为要在后期组装的素材做音轨，或者做完全没有视频的场景音频。

### 何时选它：决策表（When to choose it — decision table）

| 你需要 | 用 | 为什么 |
|----------|-----|-----|
| 整场戏的音轨：几个说话人 + 音乐 + 音效 + 环境声，一次混好 | **Seed Audio 1.0**（`seed_audio`） | 一次生成场景音频；剧本式提示词驱动整个混音 |
| 一条干净的人声轨（旁白、单人画外音） | **`text2speech_v2`**（选一个引擎） | 单人声 TTS：更简单，可选引擎 |
| 声音烤进生成的视频里，与画面动作和嘴同步 | **Seedance `generate_audio`**（视频内） | 原生联合生成：音频和画面在同一次生成里（见 § Audio as a Conditioning Input） |

### 已核实的参数面（Verified surface）[OFFICIAL — model spec 2026-08-01]

模型 id `seed_audio`（output_type `audio`）。参数：

| 参数 | 范围 / 选项 | 默认 |
|-------|-----------------|---------|
| `format` | wav / mp3 / pcm / ogg_opus | wav |
| `sample_rate` | 8000–48000 Hz | 24000 |
| `speech_rate` | −50..100 | 0 |
| `loudness_rate` | −50..100 | 0 |
| `pitch_rate` | −12..+12 | 0 |
| `voice_type` + `voice_id` | preset \| element，**必须一起出现** | 无 |

媒体职责：`image_references` + `audio_references`。按 fal 的 schema：最多 **3 段参考音频**（每段 ≤30 秒，≤10MB）**或一张图像参考，二选一**：图像和音频参考不能组合。在提示词里按加载顺序引用参考音频：`@Audio1`、`@Audio2`、`@Audio3`。

### 剧本格式提示（Script-format prompting）[EMPIRICAL — community guides, NOT official docs]

本小节的一切都是社区收敛出的实践，不是规格：当作起点，不是保证。把提示词写成一份**广播剧剧本**：

- 用场景标题开头：`[Scene: busy coffee shop, morning]`
- 说话人标签加情绪括注：`Host (warm, upbeat): "…"`
- 在声音发生处写内联声音提示：`[sound: espresso machine, soft jazz fades in]`
- 音乐按**情绪而不是题材**写：“soft piano builds to triumphant orchestra”，而不是“cinematic score”
- **约 4 个不同说话人**是社区报告的 Seed Audio 可靠性准则，不是 schema 限制，也不是其他多说话人模型的上限
- 往约 2 分钟上限扩展之前，**先测一段有代表性的场景片段**；20 秒是试验示例，不是阶段大小，也不是组装规则
- 音频要进后期时输出 **WAV**（`format: wav`）

用共享的事件/状态规划来安排说话、回应、停顿和声音变化；保留这种广播剧格式。纯音频工作里，最终的可听状态代替结尾画面描述。完整的短语和混音连续性决定接点，而不是等长分块或说话人标签的数量。

紧凑示例：

```
[Scene: rain-soaked night market, closing time]
Vendor (tired, warm): "Last skewers — half price, take them."
Customer (excited): "Two! No — three!"
[sound: rain drumming on tarp canopy, a scooter passing in the distance]
Vendor (chuckling): "Three it is. Careful, they're hot."
[sound: coins dropped on a metal tray, charcoal hiss]
Music: a lonely muted trumpet fades in under the rain, wistful but hopeful.
```

---

## 独立音频标签页：工具目录（2026-08-01 快照）（Standalone Audio tab — tool catalog (2026-08-01 snapshot)）

在独立的音频模型路线（2026-08-01 历史快照参考；当前本包仅保留视频自带联合原生音频及外部音频参考绑定，独立音频规格文件已移除）中，界面工具（**Voiceover**：文字 → 语音；**Change Voice**：替换任意视频里的声音；**Translation**：翻译任意视频里的说话）建立在下列模型之上：

| 模型 id | 名称 | 做什么 | 可用性 |
|----------|------|--------------|--------------|
| `seed_audio` | Seed Audio 1.0（字节跳动） | 一次生成整场音频：对白 + 音乐 + 音效 + 环境声（§ 上文） | 通用 |
| `qwen_audio_tts` | Qwen Audio 3.0 TTS Flash（阿里巴巴） | 表现力 TTS：用自然语言 `instruction` 控制情绪/方言/语速，预设或克隆的参考元素音色，13 种语言提示 | 通用 *（2026-08-01 新增）* |
| `text2speech_v2` | Text to Speech V2 | 单人声 TTS；引擎通过 `variant` 选择：`elevenlabs`、`minimax`、`seed_speech`、`vibe_voice`、**`cozy_voice`** *（新）*；预设或参考元素音色（`voice_type` + `voice_id`） | 通用 |
| `sonilo_music` | Sonilo Music（FAL） | 可控时长的文生音乐 | **仅游戏管线** |
| `mirelo_text_to_audio` | Mirelo Text to Audio（FAL） | 可控时长的文生音效 | **仅游戏管线** |
| `inworld_text_to_speech` | Inworld TTS（FAL） | 预设音色 TTS，约 110 个音色，覆盖 en/zh/ja/ko/es/fr/de/ru/… | **仅游戏管线** |

`text2speech_v2` 里的引擎选择：交付是多语言画外音/旁白时选 **seed_speech**；需要细腻的情绪/语气控制时选 **elevenlabs**（Eleven v3）；长篇旁白选 **vibe_voice**。这些是独立的音频生成器，不同于视频生成时烤进 Seedance 2.5 / 2.0 的原生联合音频。（目录反映 2026-08-01 快照；报价或说明可用性之前先在线核实。）

### 生成后的画外音：Supercomputer 流程（Post-generation voice-over — Supercomputer workflow）[DEMO]

一种完全不在提示词里写音频的生成后替代方案：把**成片**上传到 Supercomputer，要求一段分析式的画外音（例如“Analyze the video and create a voiceover for it in the style of wildlife documentaries”）：智能体分析素材、写稿，并提供可选的声音。Higgsfield 的 Seedance-4K 教程里演示过；适合画面已锁定、只缺旁白的情况。

---


## 特殊发声与人声通道范例

> 本节承接 [音频指南](higgsfield-audio.md) 的工作室 `[声音]` 与 `声音：<>` 分流速查，提供完整可复制写法与声腔反差参考。

### 1. 声腔心理细节与声意反差（高光对白提质）

关键情绪或摊牌对白避免只写笼统的“低声说 / 急切说”，优先把**生理微颤与“声音和字面打架”**写进 `[声音]` 计时行的状态描述（严禁擅改原句）：
- **声意反差**：带着客套轻笑压低声音说出最狠的威胁；句意决绝却刻意放轻成耳语逼对方凑近听清。
- **生理破绽**：极力稳住平直声线，却在最后一个词尾漏出半拍气声微哑或发颤；话到一半呼吸骤断吞咽半秒，再把后半句硬吐出来。
- **气息先行**：开口前先有一声克制吸气、鼻息冷哼或压不住的短促叹气，让情绪先于字句刺入观众耳朵。

### 2. 六类特殊人声与戏内音乐范例（工作室块格式）

```text
[声音]
对白语言：中文。
0s-1s｜林岚轻声：{Hm.}
1s-4s｜旁白/画外林岚平缓而压低声线说：{雨停之前，没人能离开这栋楼。}
4s-7s｜内心独白周远（画内闭唇无口型）紧绷微哑地说：{他已经知道钥匙在我兜里。}
7s-10s｜电话滤波声沈青带着单声道电流杂音急促说：{地下车库北口被封了，立刻上顶楼！}
10s-12s｜周远压低嗓音打断说：{来不及了，门外有人。}
11.5s-14s｜林岚压尾冷声接话：{那就走消防梯。}
14s-17s｜(戏内清唱：楼道远处传来老旧收音机里断续的女声戏腔清唱，带轻微电流底噪)
现场声为雨打窗玻璃、老旧日光灯电流嗡鸣与衣料摩擦。NO BGM。
```

**三点校验红线：**
1. **内心独白必锁闭唇**：`4s-7s` 对应段 `演出：` 必须写明“周远嘴唇紧闭微抿、眼珠微移”，防模型把内心独白硬配成张嘴说话。
2. **非语言发声不入 `{}`**：喘息、干呕、啜泣、闷哼、人群远噪或兽吼写进段内 `声音：<短促抽气，低哑喉音，远处人群哄笑>`，绝不写“男声/女声/人声”等对白词，也绝不塞进 `{}` 污染对白真值。
3. **戏内音乐可与 `NO BGM。` 共存**：括号内显式标注 `戏内` / `实景` / `画内` / `清唱` / `弹奏`，表达现场物理声源；非戏内情绪配乐仍与 `NO BGM。` 严格互斥。
