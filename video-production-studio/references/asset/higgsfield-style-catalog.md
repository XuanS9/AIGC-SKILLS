# Higgsfield 视觉风格词典与配方库（按需查阅）

> **说明：**本页是 [视觉风格主规则卡](higgsfield-style.md) 的参考词典与配方库，仅在需要查询平台具名预设、调色/布光词汇、Seedance 风格写法、语域两极或七种起步配方时按需读取；电影视觉参考匹配、资产图先定画风、全片风格短句与跨 Clip 画风连续性等日常制作规则归主规则卡。

## 核心平台风格（Core Platform Styles）

这五种风格是 Higgsfield 的具名预设。按准确名称引用。复制正文同时写出拆解后的可见特征（光、色、材质），不能只写一个预设名。

### Cinematic
**画面：**精致、高反差、鲜明的色彩、均衡的曝光：现代大片
**适合：**剧情、动作、叙事影片、广告、任何专业内容
**色彩倾向：**饱满、浓郁、干净
**提示写法：**“Style: Cinematic”
**搭配：**Dolly In、Arc、Crane Up

```
Example: A detective walks through a night market.
Style: Cinematic. Cold blue shadows, warm amber market stall light.
Shallow depth of field. 16:9.
```

---

### VHS
**画面：**复古录像带颗粒、渗色、轻微扫描线、模拟的不完美
**适合：**80/90 年代怀旧、恐怖、惊悚、复古 MV、闪回
**色彩倾向：**略微发白，暖黄和红，低反差
**提示写法：**“Style: VHS”
**搭配：**手持运镜

```
Example: Friends at a house party in 1987.
Style: VHS. Warm, grainy, slightly overexposed. 4:3 ratio.
```

---

### Super 8MM
**画面：**温暖的胶片颗粒、柔和暗角、低饱和的色彩、家庭录像感
**适合：**个人故事、爱情、怀旧、独立电影、家庭时刻
**色彩倾向：**温暖、金色、略微褪色
**提示写法：**“Style: Super 8MM”
**搭配：**手持、自然光描述、亲密场景

```
Example: A couple dancing in a sunlit backyard in the 1970s.
Style: Super 8MM. Warm grain, soft vignette edges. 4:3.
```

---

### Anamorphic
**画面：**超宽画面感（2.35:1）、横向镜头光晕、轻微桶形畸变、史诗尺度：经典好莱坞宽银幕
**适合：**动作、史诗奇幻、战争片、辽阔风景、强烈的戏剧
**色彩倾向：**高反差，深黑，饱满的高光
**提示写法：**“Style: Anamorphic”或“Style: Anamorphic, 2.35:1 widescreen”（2.35:1 是风格语域；输出画幅在平台设置里选枚举值）
**搭配：**Crane Up、360 Orbit、Super Dolly Out

```
Example: An army marches across a frozen plain at dawn.
Style: Anamorphic, 2.35:1. Deep blue-grey tones. Lens flare on the rising sun.
```

---

### Abstract
**画面：**非具象、超现实的配色、非常规的形状、艺术化
**适合：**MV、概念艺术、梦境段落、实验性内容
**色彩倾向：**鲜艳、出人意料，由概念而不是写实驱动
**提示写法：**“Style: Abstract”

```
Example: Fractured geometric shapes pulse to music in a void.
Style: Abstract. Electric blue and magenta on black. 1:1 ratio.
```

---

## 调色词汇（Color Grade Vocabulary）

不论用哪个风格预设，任何提示词里都可以用：

| 情绪 | 调色描述 |
|------|------------------------|
| 冷峻惊悚 | “Teal and orange, desaturated, high contrast” |
| 温暖怀旧 | “Golden hour amber, soft shadows, low contrast” |
| 赛博朋克 | “Neon magenta and cyan, deep shadows, HDR” |
| 恐怖 | “Sickly green-yellow, crushed blacks, desaturated” |
| 爱情 | “Soft warm pink-gold, lifted shadows, dreamy” |
| 纪录片 | “Neutral, natural light, no grade” |
| 史诗奇幻 | “Rich jewel tones, deep shadows, volumetric light” |
| 黑色电影 | “High contrast black and white, or near-monochrome” |
| 冷色科幻 | “Ice blue and silver, stark white light” |
| 末日废土 | “Desaturated orange and brown, dust haze” |

---

## 光照词汇（Lighting Vocabulary）

| 类型 | 描述 | 适合 |
|------|-------------|----------|
| 黄金时刻 | 日出后或日落前温暖有方向的光 | 浪漫、史诗、美 |
| 阴天 | 柔和漫射的光，没有阴影 | 纪录片、情感、落地 |
| 霓虹 | 来自招牌/屏幕的彩色人工光 | 赛博朋克、夜景、城市 |
| 体积光 | 光束透过空气（雾/尘）可见 | 奇幻、电影感、氛围 |
| 只有实景光源 | 所有光都来自画面里可见的光源（灯、火、屏幕） | 写实、黑色电影、亲密 |
| 侧光 | 一侧单一强光，形成深阴影 | 剧情、紧张、肖像 |
| 逆光 | 主体从身后被勾出剪影或轮廓光 | 神秘、浪漫、史诗揭示 |
| 低调光 | 大部分是暗的，只有小片光 | 恐怖、惊悚、黑色电影 |
| 高调光 | 明亮、均匀、阴影很少 | 喜剧、广告、生活方式 |

---

## 电影布光技法（Cinematic Lighting Techniques）

AI 模型反应良好的具体布光。直接在提示词里用这些术语，精确控制光怎样塑造场景。工作室格式写在 `[视觉风格]`：光源方向（画面左/右）、色温 K、反差、材质。

| 技法 | 效果 | 适合 |
|-----------|--------|----------|
| 伦勃朗光 | 暗侧脸颊上一个三角形光，一只眼被照亮 | 肖像剧情、人物登场、情绪化的访谈 |
| 蝴蝶光 / 派拉蒙光 | 顶光在鼻下投出阴影 | 魅力、时尚、美妆镜头、经典好莱坞 |
| 分割光 | 半张脸亮，半张脸全在阴影里 | 二元性、内心冲突、反派揭示 |
| 轮廓光 / 逆光 | 边缘光勾出主体轮廓 | 神秘、史诗揭示、与背景分离 |
| 有动机的光 | 场景里可见或暗示的光源（灯、窗、火） | 写实、叙事落地、自然主义剧情 |
| 实景光 | 场景内的光源（霓虹招牌、蜡烛、屏幕） | 夜景、赛博朋克、亲密的写实 |
| 明暗对照法 | 明暗区域极端对比 | 文艺复兴感、强烈戏剧、绘画式构图 |
| 高调光 | 明亮、阴影少、照明均匀 | 喜剧、广告、生活方式、干净的美感 |
| 低调光 | 深阴影占主导，小片光 | 黑色电影、惊悚、恐怖、心理紧张 |
| 黄金时刻 / 魔幻时刻 | 温暖的琥珀色定向光，长而柔的阴影 | 爱情、美、史诗风景、情感节拍 |
| 蓝调时刻 | 日落刚过冷的钢蓝色环境光 | 忧郁、过渡、安静的紧张、城市孤独 |
| 正午烈日 | 硬的顶光，阴影强烈清晰 | 沙漠、对峙、暴露的脆弱 |
| 阴天漫射 / 柔光箱 | 均匀柔光，没有硬阴影 | 肖像、纪录片、落地的写实 |

---

## 画幅指南（Aspect Ratio Guide）

| 比例 | 名称 | 适合 |
|-------|------|----------|
| 16:9 | 宽屏 | 标准视频、YouTube、影片 |
| 9:16 | 竖屏 | 抖音、Instagram Reels、Shorts |
| 2.35:1 | 变形宽银幕 | 史诗电影、最宽的宽银幕戏剧（风格语域；输出画幅以模型枚举为准） |
| 1:1 | 方形 | Instagram 帖子、艺术 |
| 4:5 | 竖幅 | 社媒静帧肖像参考（非 Seedance 2.5 视频枚举；视频输出请改用 `3:4` 或 `9:16`） |
| 4:3 | 经典电视 | 复古、VHS 感、怀旧 |

---

> **约束：**质感/光照瑕疵（纹理闪烁、风格被忽略、过曝、调色不一致）及其预防措辞，见 `negative-constraints.md` 的 Texture/Lighting Artifacts 部分。

---

## 风格最佳实践（Seedance）（Style Best Practices (Seedance)）

这些原则适用于 Seedance 2.0 / 2.5，是对上面风格词汇的补充。

### 单一风格锚点规则（One Style Anchor Rule）

一个主要的风格锚点胜过五个形容词。超过 2–3 个风格词，模型注意力会被稀释，输出变得泛泛。

**错：**`Style: cinematic, anamorphic, moody, atmospheric, dramatic lighting, film grain, desaturated, noir-inspired, high contrast, vintage feel`

**对：**`Style: anamorphic, subtle grain, muted palette`

挑出你的锚点（最重要的那一个风格元素），加 1–2 个辅助词，停下。

### “Cinematic”什么也没做（"Cinematic" Does Nothing）

每个生成的视频默认都是“cinematic”的。这个词不增加任何信息。换成具体的镜头或反差描述：

- ~~“cinematic”~~ → `shallow depth of field, warm highlights, cool shadows`
- ~~“cinematic look”~~ → `anamorphic, 2.35:1, horizontal lens flares`
- ~~“cinematic quality”~~ → `35mm film stock, natural grain, Kodak Portra palette`

### 通过 @ 参考迁移风格（Style Transfer via @Reference）

视觉风格参考胜过描述性文字。一张参考图/一段参考视频承载的风格信息，比 10 个描述词还多：

```
Match the visual style, color grading, and film texture of @Video1.
A woman walks through autumn leaves in a park.
Camera: slow tracking alongside her.
```

风格参考用于：调色、胶片模拟、光照情绪、质感、特定年代的画面。工作室格式里，这一句按参考名称写在 `[动作与声音参考]` 的职责行，标签只在开头 `[参考资产]`，并写明不用参考里的人物与场景。

### CGI 材质约定（CGI Material Contract）

写 CGI 或产品渲染时，每个表面写明 2–4 个材质属性，避免默认的“塑料光泽”：

| 属性 | 选项 | 例子 |
|----------|---------|---------|
| 基材 | 金属、玻璃、布料、陶瓷、木头、皮革 | `brushed stainless steel` |
| 粗糙度 | 哑光、缎面、光面、镜面 | `satin finish` |
| 瑕疵 | 划痕、灰尘、磨损、指纹、包浆 | `fine scratches from use` |
| 边缘 | 斜切、锐利、圆润、倒角 | `soft rounded edges` |

**例子：**`A matte ceramic vase with hairline cracks and a subtle patina, soft rounded rim, resting on rough-hewn oak.`

### 年代控制（Period Control）

不要只写年代，要写出那个年代的**材料和光照**：

- ~~“1970s style”~~ → `Kodachrome warm tones, wood paneling, orange shag carpet, tungsten bulbs casting amber light`
- ~~“1940s noir”~~ → `high-contrast black and white, Venetian blind shadows, fedora silhouettes, wet asphalt reflecting streetlamps`
- ~~“1990s home video”~~ → `Hi8 camcorder grain, autofocus hunting, timestamp overlay, oversaturated greens`（工作室默认“无字幕、无水印”；时间戳叠加只在用户明确要求时写）

---

## 语域两极：风格旋钮有相反的两端（Register Poles — the style dial has opposite ends）

`[FIELD — 13-project community harvest, 2026-07-18]`：“照片写实电影感”不是一个语域。制作项目落在旋钮上*具名的两极*，而所处的那一极决定整套镜头语法：

| 语域极 | 镜头语法 | 质感叠层 |
|---|---|---|
| **电影语域**（剧情/爱情长片） | 呼吸感手持，允许不水平，自然的运动 | 35mm 颗粒、奶白低反差、片门抖动、光晕、“四角和中心一样亮” |
| **电视广播语域**（2000 年代初的剧集） | **锁定三脚架、正面构图、停住的反应节拍、每镜最多一个运镜** | 重度柔光、高光溢出、胶转磁颗粒、平淡中性的日光 |
| **定格 / 手绘动画** | 步进式运动：“真正的 12fps，一拍二：每个姿势停两帧然后跳到下一个，绝不滑动”+ 持续的绘画式抖动 | **分离运动规则：**氛围（雪、呼出的白气、烟）**平滑**运动，人物则一拍二地步进：这是一条明确的约束，对抗视频模型默认的平滑 |
| **日式动画 / 赛璐璐** | 每镜一个具名运镜，物理/皮肤块更少（模板收紧） | “Cel-shaded 2D, clean flat fills, two-to-three value cel shading — not painterly, not 3D, no CGI smoothness” |

**风格锚点这个位置按语域换词汇。**同一个位置，不同的语言：照片写实锚定在一种摄影/导演画面上（只限短格式；块式提示词改为描述画面，按 seedance 的可测量语言规则；工作室复制正文不写导演名或片名）· 日式动画锚定在一个**美术时代**（“2000 年代初的复古动画，老派赛璐璐比例”）· 定格动画锚定在**媒介物理**（“12fps 一拍二，绘画式抖动”）。绝不把一个语域的锚点带进另一个。

**一个饱和的点缀色，留给故事。**整个语料的色彩纪律：在低饱和的调色里，剧情关键道具独占唯一的饱和点缀色（一个酸绿色的装置、一盏黄绿色的遥控器 LED）；同样的保留也可以按时间用（“黄金时刻留给反转”；在那之前一切保持平淡中性）。把这个保留明确写出来。

---

## 风格配方：七种验证过的形态（Style Recipes — seven proven shapes）

`[OFFICIAL — Higgsfield cinematic-prompt-builder skill, 2026-07]`：起步配方，每一种是一份不同的渲染约定。可以自由组合和偏离；每一种的承重部分是**“是 / 不是”的声明**。下面来源里的镜头数和时长是可选的历史示例，不是规定的结构。先选需要的事件和覆盖，再按可读性和表演分配时长。不强加 15 秒时长、等长、固定的段数或必须的主角停留。模型时长限制作用于生成片段，与配方无关。

| 配方 | 画面声明 | 结构 + 标志 | 音频 |
|---|---|---|---|
| **真人史诗** | 8K 照片写实、变形宽银幕、细颗粒：“照片写实，**不是** 3D/游戏” | 一镜到底或多镜头；一个“钩子”事件触发一个停住的慢动作节拍，然后弹回；尺度对比（微小的人物对辽阔的主体） | 画内声音；慢动作时降成闷住的真空感加心跳，随一声呼啸弹回 |
| **三维动画长片** | 鲜艳光亮的 CGI、皮克斯级风格化、皮毛/皮肤的次表面散射 | 有动机的角度变化的蒙太奇；每镜一句写明演绎的台词；需要时落一个视觉笑点（来源示例：6 镜 / 15 秒，可选） | 允许轻配乐；常常仍以音效为主 |
| **游戏过场** | UE5 实时引擎渲染：“超真实，但一看就是**游戏渲染**，**不是**电影” | 由游戏事件推动的硬切（来源示例：3 镜 / 15 秒，可选）；**固定在屏幕上的 HUD，锁定一个点缀色 hex，每个元素都列出准确文字**，HUD 永不视差（只在用户明确要求画面文字时） | 无音乐；音效加细微的界面提示音 |
| **游戏实机画面** | AAA 街机（赛车）：超饱和的引擎渲染，“游戏内画面，**不是**电影底片” | 稳如磐石的追车镜头锁定车辆，全程**没有**慢动作，实时 HUD（转速、加速、小地图） | 引擎、换挡、加速、轮胎尖啸、界面提示音 |
| **FPV / POV 一镜到底** | 一个不间断的镜头，照片写实微距，变形宽银幕 | 一段文字里按时间码写节拍；一次具名变速（240fps 子弹时间节拍 → 跳回 24fps）；微距擦过表面 | 慢动作时把环境声换成放大的节奏声 |
| **视效合成**（在源片段上） | 照片写实的实拍特效真实感；构图 + 调色从源片段**继承** | 输入锁定：底片原样保留，摄影机精确继承；唯一的添加 = 新元素 + 它的光 + 接触阴影；视差锁定到一个锚定平面 | 新元素的画内声音叠在保留的房间底噪上 |
| **怪兽 / 生物** | 8K 照片写实变形宽银幕，**原创**设计（“不基于任何系列”） | 事件驱动的切镜，每切一套光学（来源示例：约 6 切，可选）；一个重复的细节可以把开场镜头连到下一个镜头的推近；**约束规则**（“始终在海面，从不升空”）让物理和尺度落地 | 只有画内声音：隆隆声、吼叫、水爆、次声轰鸣 |

引擎侧的完整对应：HUD 配方、输入锁定与安全构建约束见 [seedance-2-0-reference.md](../platform/seedance-2-0/seedance-2-0-reference.md) 与 [higgsfield-seedance-2-5.md](../platform/seedance-2-5/higgsfield-seedance-2-5.md)。

---

## 相关模块（Related modules）
- [视觉风格主规则卡](higgsfield-style.md)：电影视觉参考匹配、资产图先定画风、全片风格短句与跨 Clip 画风连续性
- `higgsfield-camera.md`：与风格搭配的运镜控制
- [跨类型完整导演提示词模板](../compiler/template-general-director-2-5.md) 与 [完整演出范本](../compiler/template-full-performance-example.md)
