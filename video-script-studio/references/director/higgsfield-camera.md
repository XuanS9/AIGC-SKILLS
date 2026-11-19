# Higgsfield 运镜控制（Higgsfield Camera Controls）

使用平台支持的运镜预设时，写出它的**准确预设名**。自由描述的运镜不需要预设。无论哪种，都要写明视点、跟随的主体、运动路径和结尾构图。

按 [共享叙事规划](narrative-planning.md) 规划镜头覆盖，它决定完整演出格式，并优先于本地的创作默认：**阶段**是一个戏剧事件或状态转变，**镜头**是两次切镜之间连续的摄影机覆盖，**生成片段**是一次模型输出。一个镜头可以跨几个阶段；一个阶段可能需要几个镜头；支持多镜头的片段可以包含几个镜头。从观众必须看到和感受到的东西出发选择切点和时长，再让镜头覆盖适配模型的生成限制。新阶段不自动要求切镜或新片段。

工作室格式里，运镜写在 `[具体情节]` 各段的 `摄影：` 行（段头不重复运镜）（方式＋角度＋起止景别＋距离或时长＋跟谁）；段头视场角用锚点度数，`摄影：` 同时保留焦距、光圈和拍摄高度等[摄影规格](#摄影规格与可见结果)，二者不互相替代。下表的英文预设名是平台标识，照原样写；`Prompt phrase` 一列是英文原版示例。

## 逐镜摄影决策与运镜验收

**每镜都做摄影选择，不要求每镜都有摄影运动。**先定观众必须看清的事，再比较固定、镜内调度、运动和切镜。不得默认全片固定，也不得为展示专业把每镜写成推进或环绕；固定是有理由的选择，不是空白占位。

| 选择 | 可承担的观看任务 | 不能机械套用 |
|---|---|---|
| 固定 | 保住接触点、对白关系或空间尺度，让主体行动产生变化 | 不等于没有摄影设计；不能在全景强读远处细表情 |
| 推进 | 从关系逐渐集中到发现、决定或反应 | 不等于“紧张必推”；不能错过发生在画外的接触 |
| 后拉 | 揭示约束、威胁、孤立或新的空间关系 | 不等于“悲伤必拉”；地标须在同一实际空间 |
| 横移／跟拍 | 跟随行动并让相对位置、路线变化可读 | 不改变人物的真实移动速度，不让地标随主体滑走 |
| 摇镜 | 沿视线、声源或运动揭示同一空间另一对象 | 摇镜不是摄影机从刑架瞬移到远门 |

### 运动四要素

每个运动镜必须在 `摄影：` 可定位：**起始观察位置与构图 → 实际路径/方向 → 跟随对象或揭示目标 → 结束构图**。写明该镜内运动时段或速度关系；关键距离需控制时可写设计值，并在块外区分设计量与实图实测，不伪造米数。微运动的距离规范仍按下文；不得只有“缓慢推近”四字。

例如：从刑架正前的脸肩中近景开始，在本镜4秒内沿中轴后退到中景，把展开的受缚双臂与完整横梁纳入；竖柱留在人物背后，远门仍是远背景。结束仍在刑架前，人物没有被镜头带到门边。

固定镜写观察侧、主次层次、关键可见范围；为何固定（看接触、留反应、量空间）放块外导演方案。运动理由同样放块外，正文只写摄影动作，不写“本镜旨在……”或影片名。

### 三项限制与整段复查

1. 生成正文默认一镜一个主运动；有意组合仅按下文组合控制明确先后时间与空间可行性，不默认叠加推进、环绕、升高、变焦。固定后起动或运动后停住属于同一主运动，不算多镜。
2. 运动服务观看任务和真实事件时钟。不能在镜头尚未转到时让射出的箭等待，不能靠穿墙/飞越广场掩盖地点跳跃；信息重心或空间跨度改变时，优先考虑明确切镜。
3. 逐段比较景别、观察轴和主运动。连续同景别、全固定、反复推近都触发审阅而非自动失败；给具体保留理由或改法，不为消除重复随机加运动。3秒不强迫切、10—12镜也不是配额。

将摄影选择、运动四要素/固定理由、接触可见性及接缝轴线检查纳入[逐镜执行性三轮审阅](shot-executability.md#5-三轮语义检查是交付门槛)。镜数、运动名称或lint零退出码不证明运镜自然；真实素材空间、镜头路径和生成效果仍须小样。未经用户授权，不用运镜优化改变既定剧情、对白或揭晓顺序。

## 摄影规格与可见结果

**默认写法是“摄影规格＋可见结果”，不把参数只留在块外，也不以“模型未必精确执行”为由删掉参数。**适用于新写/完整改写的真人及摄影化视频提示词，首次样本也一样；先经导演思维校对，再进入复制正文。

- **整条基准进入 `[镜头]`：**摄影机型号/成像参考、画幅基准与镜头类型或系列，每条独立提示词写一次，不逐镜重复；跨Clip复用同版全片基准。用户未指定且有设计授权时由导演选择具体参考，标为设计，不伪称实拍设备。源视频编辑/延伸继承源成像特征；设备未知写“源成像参考”，不编造原片型号。
- **逐镜规格进入 `摄影：`：**每个真实镜头的起始摄影行写焦距及画幅/等效基准、f值或T值、拍摄高度及角度、固定/运动方式、焦点对象和景深结果。例如“85mm全画幅等效视角，f/2.8作为浅景深参考；摄影机与人物眼睛同高”。人物镜不只用“平视”代替高度；物件/风景写桌面、水面、地面或实际地标高度，必要时用设计米数。同镜跨时间段时未变规格不重复，变化时写明；不靠拆段虚增镜头，不跨独立提示词写“同上”。
- **参数必须伴随效果：**说明谁清楚、谁虚化、哪些前后层仍可辨；有转焦/跟焦写触发和起止对象。不能只列“ARRI、85mm、f/1.4”就算完整，也不能只有“电影感、浅景深”。景别、焦距、观察距离、光圈与关键反馈必须相容；参数冲突先修导演方案。
- **段头保留现有格式：**时间、景别、视场角锚点不变。锚点是构图提示，不宣称与毫米数精确换算；真实光学计算需明确画幅、裁切与视场角测量方向。摄影参数属于成像设计参考，不是API器材设置，不保证精确模拟；时长/分辨率等实际平台设置仍在块外。f/T区别及景深校对见下节。
- **适用性与旧稿：**二维/非摄影化动画、原生格式硬限制、用户明确精简或源成像设备未知时，按已定媒介/格式写对应视角、拍摄高度与清晰层次，块外说明省略器材数值的具体原因，不硬塞摄影品牌。历史项目不追溯重写；局部改词核有效原设计，只有受影响摄影项才补改。真人新稿不能仅以“按需”“可见效果更重要”为由漏掉上述默认项。

局部示例（不是完整Clip）：

```text
8s-12s｜切至林岚面部近景｜视场角29°
摄影：85mm全画幅等效视角，f/2.8作为浅景深参考；摄影机与林岚眼睛同高，固定拍摄。林岚位于画面左侧，右侧留出视线空间；焦点持续锁在近侧眼睛，面部清楚，背景墙面柔和虚化。
```

## 摄影与光学设计校对

在[导演执行稿（含预演校对）](directorial-shot-design.md#导演执行稿含预演校对)中，摄影不止检查“动不动”，还要检查如何引导注意。先明确要读清的人、物、接触和关系，再选择光学；不按情绪自动套85mm、大光圈或浅景深。

- **全片基准：**按[摄影规格与可见结果](#摄影规格与可见结果)继承或明确摄影机型号/成像参考、画幅/成像媒介、镜头类型与视觉版本，并落实到每条正文的 `[镜头]`；二维/源成像等例外有具体依据。品牌不能代替布光、构图与调色，也不代表模型实际使用该设备。
- **逐镜视角与距离：**核景别、观察距离、拍摄高度、视场角与前中后景关系是否相容。默认记录并在正文保留焦距及画幅/等效基准，不能只写一个毫米数；透视由观察位置决定，不把“长焦压缩”当作不改变机位就能改变透视的命令。段头锚点与摄影行规格并存。
- **逐镜焦点与景深：**每镜明确主要清晰对象和需要可读的层次；有意失焦也说明观看依据。选择谁清楚、谁柔化或仅轮廓可辨；转焦写触发、起点、终点与时间窗口，跟焦核移动主体是否持续可读。不因栏位新增转焦。
- **光圈参考：**默认明确f值或电影镜头T值及设计用途，落实到逐镜正文；T值是透光标定，不当作精确景深数值。景深还依赖画幅、焦距、距离和主体前后间距，不能仅凭f/1.4保证两张不同距离的脸都清楚，也不能仅凭f/8保证远近全部清晰；微距更需核清晰范围。
- **一致性：**焦外不能吃掉本镜必要线索、关键听者反馈或接触点；镜头推进/跟随后重核焦点、裁切、遮挡和轴线。光圈/曝光参考不改变已定世界光源，参数是设计建议而非实测或效果保证。

导演层保留选择与依据；生成层同时保留规格并写出可见结果，例如“85mm全画幅等效视角，f/2.8作为浅景深参考；摄影机与人物眼睛同高，近侧眼睛持续清晰，背景灯光柔化为光斑”。不得在编译时删除已选参数、只交效果词，也不得反过来省掉效果。实际平台若有器材控件另核支持，文字成像参考不冒充已设置控件。

**文字校准例（不是完整提示词，未生成）：**双人前后站位、钥匙交接且后方听者反应是重点。若方案写“大光圈、只锁近侧眼睛、后人完全虚化”，即使参数齐全也失败；先在原预算内选择可读的同框景深、调整站位或有依据地切入听者，再编译。不得只加一句“听者表情清楚”掩盖光学与调度冲突。

## 速查（QUICK FACTS）
*路由辅助：实际规则见链接章节。*
- 按类别的具名预设表：推轨 / 升降 / 环绕 / 变焦 / 跟随 / 特殊 / 时间 / 穿越物体 / 载具，加上角度和景别；**使用平台预设时写准确的预设名** [→](#推轨运动dolly-movements)
- 相容的运动组合，以及固定摇和滑行的选择，都是镜头覆盖的选项；先后进行的组合要写明时间 [→](#组合运镜控制combining-camera-controls)
- **情绪同步是可选的运镜策略**：7 个语域提供示例；由观看需要和用户指令决定镜头覆盖 [→](#镜头与情绪同步按焦点角色的情绪运动camera-emotion-sync--movement-per-focal-character-emotion)
- [OFFICIAL] 按镜头*目的*选镜头和光圈（85/100mm F1.4 紧凑情绪近景 …… 45mm 微距 F2.8），并配上常用的锁焦和禁止畸变的句子 [→](#按镜头目的选镜头与光圈lens--aperture-by-shot-purpose)
- 按类型的镜头时长：[OFFICIAL] 来源的可选节奏示例，不是配额，也不是生成限制；动作、对白和情绪的可读性决定长度 [→](#按类型的镜头时长shot-duration-by-type)
- 微运动需要精确距离：写明总行程加时间（“7 秒内只移 10–15 厘米”）；物理移动绝不写 `zoom` [→](#微运动需要精确距离micro-moves-need-exact-distances)
- Seedance：单一运动规则、按题材的预设、可靠措辞库、通过 `@Video` 迁移运镜 [→](#seedance-运镜最佳实践seedance-camera-best-practices)
- `@Video` 参考能可靠读取什么（世界、材质、物理、镜头性格），做不到什么（逐帧精确续接、身份）[→](#视频参考能读什么不能读什么video-reference--what-it-reads-and-what-it-cant)

---

## 推轨运动（Dolly Movements）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Dolly In** | 平滑地直线靠近主体 | 亲密、揭示、累积紧张 | "Camera Dolly In toward her face" |
| **Dolly Out** | 平滑地直线远离主体 | 孤立、离开、展开语境 | "Camera Dolly Out revealing the empty square" |
| **Dolly Left** | 向左横移跟拍 | 跟随水平运动、揭示场景 | "Camera Dolly Left tracking alongside the runner" |
| **Dolly Right** | 向右横移跟拍 | 跟随水平运动、揭示场景 | "Camera Dolly Right as the car accelerates" |
| **Dolly Zoom In** | 向前推轨同时拉远焦距 | 眩晕、震惊、顿悟（希区柯克效果） | "Dolly Zoom In — subject stays size as background rushes away" |
| **Dolly Zoom Out** | 向后推轨同时推近焦距 | 被压垮、孤立、世界收拢 | "Dolly Zoom Out — city swallows the figure" |
| **Super Dolly In** | 夸张地快速冲向主体 | 突然的震惊、紧急的揭示 | "Super Dolly In on the handprint on the window" |
| **Super Dolly Out** | 夸张地快速后拉 | 戏剧性的尺度揭示、语境突变 | "Super Dolly Out to reveal the entire burning city" |

---

## 升降运动（Crane / Vertical Movements）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Crane Up** | 摄影机从地面/主体高度向上升 | 揭示范围，从亲密过渡到宏大 | "Crane Up from the soldier's hands to the war-torn landscape" |
| **Crane Down** | 摄影机从高处下降 | 从上方介绍地点，落到个人 | "Crane Down from the skyline to the lone figure on the street" |
| **Crane Over The Head** | 正上方的上帝视角 | 脆弱、监视、编舞 | "Crane Over The Head — top-down view of the crowd" |
| **Levitation** | 平滑向上漂浮，像梦 | 神秘、超越、灵魂出窍 | "Camera Levitates from her feet to her serene face" |

---

## 环绕运动（Orbit / Arc Movements）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **360 Orbit** | 绕主体一整圈 | 情感孤立、戏剧强调 | "360 Orbit around the boxer in the ring" |
| **Arc** | 绕主体半圈扫过 | 揭示、情感转折点 | "Camera Arcs slowly around the two detectives" |
| **Lazy Susan** | 慢速转盘式旋转，主体居中 | 产品镜头、人物登场、服装展示 | "Lazy Susan around the antique watch on the table" |
| **Robo Arm** | 精密的机械弧线，复杂路径 | 编排好的场景、产品揭示 | "Robo Arm sweeps from headlights over the roof of the car" |

---

## 变焦效果（Zoom Effects）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Crash Zoom In** | 突然快速推近主体 | 震惊、顿悟、强调一个细节 | "Crash Zoom In on the bloody handprint" |
| **Crash Zoom Out** | 突然快速拉远 | 断开、突然更宽的语境 | "Crash Zoom Out revealing the battlefield" |

---

## 跟随 / 动作运动（Follow / Action Movements）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **FPV Drone** | 像无人机一样快速灵活地穿梭 | 追逐段落、空中动作、动能 | "FPV Drone chasing the motorcycle through the warehouse" |
| **Action Run** | 低机位跟在奔跑的主体身后 | 追逐、逃跑、追捕 | "Action Run — camera low behind him, matching his sprint" |
| **Handheld** | 有机的手持晃动感 | 纪实真实、亲密、混乱 | "Handheld camera jostling with the crowd" |
| **Head Tracking** | 摄影机锁定角色头部运动 | 第一人称的强度、迷失方向 | "Head Tracking as the boxer staggers after the punch" |
| **Snorricam** | 摄影机装在演员身上，背景晃动 | 压力、醉酒、强烈情绪 | "Snorricam locked on her face as the room spins" |

---

## 特殊 / 电影感（Specialty / Cinematic）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Bullet Time** | 主体定格/慢动作，摄影机绕行 | 动作高潮、冲击瞬间 | "Bullet Time around the leaping assassin" |
| **Dutch Angle** | 摄影机斜着倾斜 | 心理紧张、不稳定、恐惧 | "Dutch Angle as the conspirators whisper" |
| **Fisheye** | 广角畸变，弯曲透视 | 超现实、滑板、实验 | "Fisheye lens capturing the skateboarder's trick" |
| **Whip Pan** | 快速横向模糊摇镜 | 动态转场、跟随快速动作 | "Whip Pan from the thief to the officer" |
| **Overhead** | 正上方鸟瞰 | 编舞、空间关系、脆弱 | "Overhead shot of the dancers forming patterns" |

---

## 时间类（Time-Based）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Hyperlapse** | 移动摄影机加延时 | 城市变化、旅行段落 | "Hyperlapse down the boulevard from dawn to dusk" |
| **Timelapse Human** | 固定摄影机，人的活动快进 | 日常、城市脉搏 | "Timelapse Human — subway platform, people rushing" |
| **Timelapse Landscape** | 固定摄影机，自然/风景随时间变化 | 天气变化、四季、日出日落 | "Timelapse Landscape — mountain valley sunrise to dusk" |
| **Low Shutter** | 慢快门，快速运动产生拖影 | 速度、紧迫、迷醉 | "Low Shutter on the spinning dancer — silhouette blurs" |

---

## 穿越物体（Through-Object）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Through Object In** | 摄影机穿过一个窄物体进入新空间 | 揭示秘密、创意转场 | "Camera glides Through Object In — through the keyhole into the dusty study" |
| **Through Object Out** | 摄影机从窄处穿出，揭示外部 | 从封闭到开阔的转场 | "Through Object Out — pulls back through the cabin window into the blizzard" |
| **Mouth In** | 摄影机推进角色张开的嘴里 | 超现实转场、进入回忆/梦境 | "Mouth In transition — camera enters the storyteller's mouth into the fantasy world" |

---

## 载具 / 动作特殊（Specialty Vehicle / Action）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Car Chasing** | 低机位贴地跟随高速车辆 | 高速追逐 | "Car Chasing — camera hugs the side of the black car through the streets" |
| **Car Grip** | 摄影机装在车上，随车移动 | 沉浸式载具段落 | "Car Grip — fixed to the hood, shaking on every bump" |
| **Buckle Up** | 剧烈颠簸的晃动 | 颠簸、湍流、失控 | "Buckle Up as the car skids around the corner" |

---

## 俯仰与视角：机位角度（Pitch & Perspective — Camera Angles）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Low Angle** | 仰拍主体 | 权力、主导、英雄感 | "Low angle looking up at the general on horseback" |
| **High Angle** | 俯拍主体 | 脆弱、渺小、暴露 | "High angle looking down at the lone figure in the empty hall" |
| **Eye Level** | 中性高度，对话感 | 对白、纪实、落地的场景 | "Eye level, two characters facing each other" |
| **Bird's-Eye View** | 正上方垂直向下 | 地图、编舞、上帝视角 | "Bird's-eye view of the marketplace from above" |
| **Worm's-Eye View** | 极低机位，垂直向上 | 高耸的尺度、超现实、异世界 | "Worm's-eye view looking up through the forest canopy" |
| **Ground Level** | 摄影机贴在地面上 | 与地形亲近、小主体、冲击 | "Ground level — ants marching across cracked earth" |
| **Canted Angle Left** | 地平线倾斜，向左偏（荷兰角） | 不安、紧张、心理扭曲 | "Canted angle left as the hallway stretches ahead" |
| **Canted Angle Right** | 地平线倾斜，向右偏（荷兰角） | 不安、紧张、心理扭曲 | "Canted angle right — the interrogation room feels wrong" |
| **Static Oblique** | 斜角透视，偏轴构图 | 风格化构图、不安、视觉趣味 | "Static oblique angle on the staircase" |
| **Over-the-Shoulder (OTS)** | 摄影机在一个人肩后，对着另一个人 | 对话构图、正反打 | "OTS from behind the detective, facing the suspect" |
| **POV / First Person** | 摄影机**就是**角色的眼睛 | 沉浸、恐怖、主观体验 | "POV — hands push open the heavy wooden door" |
| **Two-Shot** | 两个主体同框 | 关系、对峙、对白 | "Two-shot of the couple walking along the pier" |
| **Cowboy Shot** | 大腿中部以上 | 西部对峙、角色气场、随时动手 | "Cowboy shot — hands hovering near the holster" |

---

## 景别（Shot Sizes）

| 控制 | 作用 | 适合 | 提示示例 |
|---------|-------------|----------|---------------|
| **Extreme Long Shot (ELS)** | 辽阔风景，主体很小或不在 | 建立地点、孤立、史诗尺度 | "Extreme long shot — lone figure crossing the salt flat" |
| **Long Shot / Wide Shot (LS/WS)** | 全身可见加周围环境 | 在环境里建立角色、动作戏 | "Wide shot of the dancer on the empty stage" |
| **Medium Long Shot / Cowboy (MLS)** | 大腿中部以上 | 角色姿态、西部对峙、群体关系 | "Medium long shot — the three outlaws face the sheriff" |
| **Medium Shot (MS)** | 腰部以上 | 对白、采访、一般叙事 | "Medium shot — she leans against the bar, arms crossed" |
| **Medium Close-Up (MCU)** | 胸部以上 | 情感对话、反应镜头 | "Medium close-up as he reads the letter aloud" |
| **Close-Up (CU)** | 脸占满画面 | 原始情绪、强度、亲密 | "Close-up on her face — tears welling, jaw tight" |
| **Extreme Close-Up (ECU)** | 单一部位（眼、手、嘴） | 紧张、细节、心理强度 | "Extreme close-up on the twitching eye" |
| **Insert Shot** | 物件或动作的细节 | 剧情细节、时间压力、质感 | "Insert shot — the clock hand ticking past midnight" |

---

## 组合运镜控制（Combining Camera Controls）

叠加两个相容的运动能得到更丰富的镜头：

| 组合 | 效果 | 例子 |
|-------------|--------|---------|
| Dolly In + Dutch Angle | 收紧的紧张 + 不稳定 | 反派揭示 |
| Crane Up + 360 Orbit | 史诗的尺度揭示 + 孤立 | 最终战结尾 |
| FPV Drone + Crash Zoom In | 动能 + 突然聚焦 | 追逐高潮 |
| Handheld + Action Run | 粗粝真实 + 追捕紧迫 | 逃跑段落 |

**避免同时进行相互冲突的运动：**不要在同一瞬间同时要求 Dolly In 和 Dolly Out，或 Crane Up 和 Crane Down。一个连续镜头可以在一个有动机的事件处反向运动，前提是写明路径和终点。

**先后进行与同时进行的组合。**上表列的是*同时*组合（两个运动同时发生）。制作实践还用*先后*组合：第一阶段摇镜跟随角色，角色停下时推近到脸上。在提示词里写明顺序和时间（`Camera pans left from 0-3s tracking the character, holds, then pushes in on the face from 4-8s`），让模型把运动渲染成分开的阶段，而不是糊成一个含糊的运动。

**固定摇与滑行。***摇*的摄影机从固定位置旋转；*滑行*的摄影机在空间中平移。制作实践在大多数覆盖里更偏好固定摇而不是滑行：固定摇读起来是一个选定的视点、有引导的注意；滑行读起来是没有着落的。写清你指的是哪一个：`the camera stays in position and pans to follow him` 与 `the camera glides alongside him as he walks` 不同。

> **约束：**与运镜有关的时间/一致性瑕疵（矛盾的运动、运镜不起作用、静止的 I2V）及其预防措辞，见 `negative-constraints.md` 的 Temporal/Consistency Artifacts 部分。

---

## 镜头与情绪同步：按焦点角色的情绪运动（Camera-Emotion Sync — Movement per Focal Character Emotion）

在服务场景时，摄影机可以充当焦点角色的情绪替身。这是一个可选策略：按用户指令、视点、空间可读性和事件来选择运动、镜头和时长。刻意的情感距离、对比，或在情绪变化中保持镜头不动，都成立。

七个语域提供可选示例；时间和拍摄设置不是通用的：

| 焦点角色的情绪 | 运镜处方 |
|---|---|
| 愤怒 / 暴怒 / 紧张 / 绷着 | 呼吸感手持，抖动而不稳：断续的呼吸节奏，两个轴上都有可见的微抽动，幅度小，节奏不规则。避免稳定器。 |
| 平静 / 掌控 / 自信 | 呼吸感手持，平稳：稳定的呼吸频率，规则的微幅度。稳定器用得很轻，但仍是活的。 |
| 悲伤 / 脆弱 | 手持，慢，低：更低的呼吸频率，摄影机微微向下漂，操作者的分量感觉更重。 |
| 震惊 / 揭示 | 可选的固定停留 + 缓慢推近或后拉；0.5–2 秒的停顿是一个例子，时长由实际的揭示和反应决定。 |
| 动作 | 支持时可选 60fps / 180° 快门以得到干净的运动；按预定的画面和实际平台选择帧率和拖影。支持的设置与文字分开写。 |
| 最后一拍 / 定论 | 可选的顶拍定格：正上方，时间停止，所有位置锁定。0.3–0.5 秒的标点是一个例子；按结尾选择构图和长度。 |
| 情绪崩溃 / 角色需要空间 | 从中景/近景缓慢后拉到远景：“把角色留给他自己”。制作团队为情感时刻（角色抽泣、蜷缩，或者需要被看见但不被逼迫）命名的技法；拉开摄影机给观众视觉距离，读起来是情感空间而不是抛弃。 |

### 一个镜头内的情绪弧线（Emotional arcs within a single shot）

当焦点角色的情绪在一个连续镜头里*变化*时（例如一个镜头里从暴怒到克制），如果选择了情绪同步，摄影机可以随之变化。把这个选项写成具名的阶段：

- 开场阶段：按进入时的情绪给出运镜处方
- 过渡阶段：描述镜头性格怎么转变（手持幅度减小、漂移停下、推近放慢）
- 收尾阶段：按离开时的情绪给出运镜处方

把任何选择的运镜变化绑定到一个可见事件上；稳定的视点也可以撑住这段弧线。

> **用情绪同步时，先理清情绪，再选镜头。**上面七个情绪语域按*具名*情绪追踪（愤怒、平静、悲伤、震惊）。用户给出泛泛的情绪（“惊讶”“紧张”）时，第一步是把它拆成一个具体的具名语域：“是哪一种 X？”澄清模板见 `higgsfield-prompt.md` § Generic-Emotion Decomposition。

### 按镜头目的选镜头与光圈（Lens + aperture by shot purpose）

`[OFFICIAL — Higgsfield shotlist-builder skill, 2026-07; re-authored from the Chinese source]`：以下数值是上游选型示例，不是每个情绪固定对应的参数或效果保证。先执行[摄影与光学设计校对](#摄影与光学设计校对)；当前工作室按[摄影规格与可见结果](#摄影规格与可见结果)把已选焦段、光圈、拍摄高度及清晰范围一起写入正文。

| 目的 | 镜头 | 光圈 |
|---|---|---|
| 极紧的情绪近景（额头到下巴占满画面） | 85mm 或 100mm（视场角 29° 或 18°） | F1.4 |
| 中景对白、双人镜头 | 50mm（视场角 47°） | F2.0–F2.8 |
| 远景 / 建立镜头 | 35mm（视场角 63°） | F4–F5.6 |
| 插入 / 物件细节（焦点锁在物件上） | 50mm 或 85mm（视场角 47°/29°） | F1.4 |
| 微距（毛孔、水珠、布料） | 45mm 微距：没有对应的视场角锚点；块式提示词里用主体尺度描述微距构图 | F2.8 |

打算保持焦点和直线几何的镜头可用的两句预防句；用户指令要求转焦或畸变时省略或修改：

- **插入镜头和紧近景锁焦：**`"focus plane locked on [object] from first frame to last — no focus drift, no rack focus, no autofocus hunting."`
- **广角/快镜头禁止畸变：**`"straight rectilinear lines, no barrel or pincushion distortion, no fisheye, no wide-angle warp."`（段头视场角仍使用度数锚点；正文摄影行同时保留焦距/光圈，遵循[摄影规格与可见结果](#摄影规格与可见结果)，不继承旧资料“绝不用毫米”的限制。）

### 按类型的镜头时长（Shot duration by type）

在确定事件、台词说出、可见反应或情绪弧线之后，再分配镜头时长。下面的范围是来自 shotlist-builder 来源的**可选节奏经验**，不是必须的长度，也不是切分 15 秒的配方。表演需要多久读出来就停留多久；注意、信息或因果需要时就切。没有固定的切镜数，也不要求主角停留。

| 镜头类型 | 示意剪辑时长 |
|---|---|
| 闪现的建立镜头 / 硬切开场（一瞬的远景） | 闪现 0.3–0.5 秒；地理需要被看清时更长 |
| 一句中等长度的台词 | 3–7 秒 |
| 带情绪弧线的无台词反应 | 5–10 秒 |
| 插入 / 远景 / 定格 | 0.3–2 秒 |
| 有完整弧线的情绪近景（例如 5–7 个表演节拍） | 8–15 秒 |

这些是剪辑上的镜头长度，不是 API 时长设置。短插入可以从一条合法生成里裁出来；更长的镜头可能需要支持的延伸，或者用离开/进入状态匹配的连贯片段。Seedance 2.0 的 **4–15 秒**范围按每次生成算，其他模型和模式有自己的限制。运镜时间与所选镜头时长保持一致，并在剪辑里核实结果。

### 微运动需要精确距离（Micro-moves need exact distances）

非常慢的推轨，要写明总行程**和**时间，否则模型会把运动做过头：`"over the full 7 seconds the camera pulls back only 10–15 centimeters — slow enough to barely register. No zoom, no sudden push."` 物理移动绝不写 `zoom`：写 dolly / track / push-in / pull-out。

**并且反过来检查：写出的运动必须能产生写出的结尾构图。**“缓慢推近”不可能从远景结束在大特写上，10 厘米的后拉也落不出一个全身揭示。运动和结尾构图对不上时，提示词内部就是不可能的：模型会选一个、即兴另一个。从更便宜的那一边修：加大运动（写出更大的行程），或缩小构图变化。`[EMPIRICAL — third-party director-skill evaluations 2026-08-09; re-derived]`

---

## Seedance 运镜最佳实践（Seedance Camera Best Practices）

> 这些最佳实践适用于 Seedance 2.0 / 2.5 视频生成。

### 单一运动规则（The One-Move Rule）

Seedance 文字驱动的运镜补救：叠加的运动导致抖动、意外旋转或失败时，每个镜头试**一个主运动**。这是针对模式的可靠性经验，不是对连续摄影机路径的通用禁令。工作室模板 `[镜头]` 里的“一段只做一个主运动”就是这条规则。

**错：**`Camera: dolly push forward while panning left and tilting up to reveal the skyline`
**对：**`Camera: slow dolly push from medium shot to tight close-up over 8 seconds`

如果这个补救需要分开覆盖，就拆成写明连续性的几个镜头；所选模式能渲染时，保留已批准的连续镜头。

### 按题材的运镜预设（Genre-Based Camera Presets）

这个模式下的可选起点；“避免”一列标出常见的不匹配，不是对用户指令或有动机的覆盖的禁令。

| 题材 | 主运镜 | 次运镜 | 避免 |
|-------|---------------|-----------|-------|
| 产品 / 电商 | 环绕、缓慢推近、固定 | 升降下降揭示 | 手持、甩镜 |
| 生活方式 / 社媒 | 手持、固定、缓慢摇 | 并行推轨 | 荷兰角、急推 |
| 剧情 / 叙事 | 缓慢推近、推轨后拉、跟拍 | 升起 | 快速运动、急推变焦 |
| MV | 甩镜、急推变焦、快速跟拍 | 360 环绕 | 固定（太闷） |
| 恐怖 | 慢慢潜近（推轨）、固定停留、荷兰角 | 降下 | 快速跟拍（打断紧张） |
| 动作 / 追逐 | FPV 无人机、跟拍、手持奔跑 | 急推 | 固定、慢速环绕 |
| 风景 / 旅行 | 升起、缓慢摇、无人机掠过 | 推轨后拉揭示 | 手持、紧景别 |
| 喜剧 / 社媒 | 固定（冷面）、急推变焦 | 甩镜 | 慢速的戏剧性运动 |

### 可靠措辞库（Reliable Phrasing Library）

这些措辞产出稳定、可预期的结果：

| 意图 | 可靠措辞 |
|--------|----------------|
| 不动 | `locked-off static camera, no movement` |
| 缓慢靠近 | `slow dolly push from medium shot to tight close-up over 8 seconds` |
| 跟随主体 | `handheld tracking following the subject, subtle shake, not chaotic` |
| 揭示尺度 | `crane shot rising from ground level to overhead` |
| 绕主体 | `smooth 180-degree orbit at eye level, constant distance` |
| 戏剧性变焦 | `crash zoom from wide to extreme close-up on impact` |
| 第一人称移动 | `FPV camera weaving through the environment at walking pace` |

中文提示词里对应写法：固定写“固定，平视，不推拉”；推近写“用 N 秒从中景推近到近景”；横移写“以 N km/h 横移跟随某人”。

### 通过 @Video 参考迁移运镜（Camera Transfer via @Video Reference）

实现复杂摄影机运动最安全的办法，是从参考里克隆：

```
Match the camera movement from @Video1. A dancer performs on a rooftop at sunset.
```

这绕过了单一运动规则，因为模型直接从参考里提取摄影机数据，而不是解读文字指令。

### 双视频参考（Dual Video Reference）

动作参考和运镜参考可以来自**不同的**视频。清楚地分开它们：

```
Reference @Video1 for the character's movement and choreography.
Reference @Video2 for camera movement only.
A martial artist performs a spinning kick in a dojo.
```

## 视频参考：能读什么，不能读什么（Video Reference — What It Reads, and What It Can't）

本仓库在好几个地方记录了 `@Video` 参考的用法（上面的运镜迁移、`higgsfield-style` 的调色延续、`higgsfield-audio` 的音色）。视频参考能可靠读取什么、哪里不足、完全做不到什么，这条能力边界在这里记录一次，适用于所有这些用法。

### 能可靠读取的（What It Reads Reliably）

`@Video` 参考能可靠地把源片段的这些属性带进生成：

- **世界设计**：整体环境、布景构造、光照逻辑、配色、氛围。
- **材质与质感**：表面的样子（湿木头、绳子、水的表现、布料的重量）。
- **物理与运动风格**：物体怎么动，水怎么表现，动作的重量和能量。
- **镜头性格**：摄影机操作的整体感觉、离主体的远近、它的运动词汇。
- **制作水准**：高预算还是低预算的感觉，整体的电影语域。
- **调色**：色调处理、反差、饱和度。
- **天气与环境条件**：风暴强度、雨的密度、雾、光的质量。

### 读取不太可靠的（What It Reads Less Reliably）

这些属性的迁移不稳定。设计提示词时不要依赖它们：

- **逐帧精确的动作续接**：要求模型精确接上上一帧结束的地方是不可靠的。参考理解的是当时发生的事的能量和世界，而不是每个元素精确的最终位置。
- **精确的角色身份**：角色身份锁定用图像参考，不用视频参考。视频参考读世界和能量比读脸或服装精度更好。
- **具体的对白或音频**：音色特征可能会带过来，但不保证精确的声音表演。

### 按用途的四种参考写法（Four Reference Patterns by Purpose）

在提示词里写明参考的任务。选与你想让参考做的事相符的写法：

| 用途 | 写法 |
|---|---|
| 世界连续 | `@Video1 — use for world continuity: same set construction, same lighting logic, same atmosphere, same production quality level` |
| 动作能量连续 | `@Video1 — use for action energy continuity: same event still in progress, same intensity of impact, same physical weight and momentum` |
| 镜头性格 + 制作感 | `@Video1 — use for camera character and production feel: same cinematic register, same operator presence, same overall quality` |
| 音色 + 表演风格 | `@Video1 — use for character voice and performance style: same vocal character, same delivery register, same performance energy` |

这种写法有效，是因为它告诉模型参考的哪个维度重要，让提示词的其余部分驱动新内容。工作室格式里，这一句按参考名称写在 `[动作与声音参考]` 的职责行，标签只在开头 `[参考资产]`。

### 硬限制（Hard Limits）

本节讲的是普通的 `@Video` 参考条件，不是 Seedance 2.5 原生的编辑/延伸或首尾帧流程；那些保留各自的母片和边界约定。不要只凭一个普通参考承诺这些结果：

- **不能从最后一帧接着某个具体动作。**如果参考片段结束在一个浪打上船，新片段不会自动以那个浪仍在打船开场。参考提供世界语境；明确写出新片段的开场动作，需要连续时继承源结尾的状态。
- **不能推翻你的提示词。**参考为生成提供信息，但不替代提示词指令。提示词和参考冲突时，通常动作以提示词为准，质感和世界感以参考为准。
- **不能单独提供角色身份。**角色一致性重要时，视频参考总要配一个图像参考。

### 承重规则（Load-Bearing Rule）

**动作以提示词为准，质感和世界感以参考为准。**提示词写发生了什么；让参考承载它看起来什么样。角色身份必须保持时，配一个图像参考。

---

## 相关模块（Related skills）
- `higgsfield-seedance-vfx`：视频到视频的素材变换：在替换世界或添加特效时逐帧保留真实的手持/驾驶镜头运动，并添加你从没拍过的计时运镜（急推、推近、揭示后拉）
- `higgsfield-image-shots`：静帧的机位角度和暗示的运动
- `higgsfield-prompt`：MCSLA 公式、提示词结构
- `higgsfield-style`：与运镜搭配的视觉风格
- `template-*.md`：演示运镜用法的带注释题材模板
