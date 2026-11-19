# 模板：字幕文字叠加

> **工作室格式：**本页示例是题材/技法写法参考，保留原始写法作对照，**不是可直接交付的格式**。交付时按 [视频提示词契约](../../compiler/video-prompt-contract.md) 编译为工作室块结构，平台设置写在复制块外，`@` 资产不重复资产信息；格式细则见 [编译模板 §1](../../compiler/template-general-director-2-5.md#1-块结构higgsfield--dreamina-seedance-25-标准)。

可直接粘贴的 Seedance 字幕叠加模板：与对白音频同步的台词文字。用于外语场景、无障碍字幕、对白突出的时刻。仅在用户明确要求字幕时使用；默认视频无字幕、`[保持一致]` 写“无字幕、无水印”。

## 在视频中的时间安排

用 [共享叙事规划](../../director/narrative-planning.md) 规划所属视频的八个语义层：资产、目标、全局视听与空间、行为、阶段、连续性、结尾画面、约束。本页保留简短的字幕指令。先找出说出的台词和语义边界，再按实际说话和阅读需要给字幕定时；不预设字幕数或阶段数，不平均分时。逐字保留对白和已有的源时间线。字幕边界不要求切镜。跨切镜保持说话人归属，并写明最后一条字幕是消失还是停留；在渲染结果上检查音画同步和可读性。

## 提示词模板

```
Display clean subtitles at the bottom-center of the frame. The
subtitle text reads: "[TEXT]". The subtitles are synchronized with
the spoken line, using simple white sans-serif text with a subtle
black shadow for readability.
```

## 字段填写

- **`[TEXT]`**：逐字写出说出的台词。每句对白一条字幕；多句对白用多条字幕提示，按时间码切开。

## 为什么用这些默认值

- **底部居中**是观众解读最快的惯例位置。
- **白色无衬线字加黑色阴影**是各种光线下视频字幕的可读性默认：亮背景靠阴影读出，暗背景靠白字读出。
- **与台词同步**符合用户预期的时机；错位的字幕会被读成另一个人在说。

只有场景的设计体系要求时才改（比如年代戏用手写字幕风格；底部居中已有画面文字，迫使字幕移到上三分之一等）。

## 另见

- `template-speech-bubble.md`（同类模板）：画面内归属于角色的对白文字
