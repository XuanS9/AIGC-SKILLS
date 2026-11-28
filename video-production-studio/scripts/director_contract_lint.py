#!/usr/bin/env python3
"""Check video-production-studio's video prompt TEXT contract (stdlib only).

Format: the Higgsfield / Dreamina Seedance 2.5 block structure written in
Chinese (block labels, fields and prose); dialogue lines keep the script's
original language (declared via 对白语言： in [声音]). Dialogue follows Higgsfield: every line lives in
[声音] as '起s-止s｜说话人＋状态＋说：{Dialogue line}', never in the action
segments. A clip with people opens on a ~1 s positioning shot whose
'0s-1s｜<名字>轻声：{Hm.}' line fixes the blocking (Hell Grind 'hm' trick).
See references/compiler/template-general-director-2-5.md § 1 块结构.

Input: one raw prompt, one fenced prompt with metadata outside, or multiple
'# Clip 1-1｜name' sections, each containing exactly one fenced prompt.
Optional --duration checks a single Clip; multi-Clip duration is read only from
outside-fence metadata such as '时长：8秒'. --dialogue-source is a same-scope
truth document with dialogue in {} or 「」.

This is a lexical/structural check, NOT semantic, model capability, real binding,
visual, speech-timing or speaker attribution validation. JSON/HTML and short-form
image/audio tasks are out of scope. Exit: 0 pass, 1 contract failure, 2 input error.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import sys

# Block order (Higgsfield omni-reference template, written in Chinese).
BLOCK_ORDER = ('参考资产', '角色', '道具', '场景', '动作与声音参考', '生成目标',
               '具体情节', '视觉风格', '镜头', '声音', '保持一致')
REQUIRED_BLOCKS = ('参考资产', '生成目标', '具体情节', '视觉风格', '镜头', '声音', '保持一致')
REFERENCE_BLOCKS = ('参考资产',)
ENGLISH_LABELS = re.compile(r'^\s*\[(Characters|Props|Scenes|Motion and Audio|Generation Goal|Stage\b[^\]]*|'
                            r'Visual Style|Camera|Audio|Maintain Consistency)\]\s*$', re.M)
HEADERS = REQUIRED_BLOCKS  # kept for importers; the required blocks
BLOCK = re.compile(r'^\s*\[([^\]\n]+)\]\s*$', re.M)
HEADER = BLOCK
LEGACY_HEADER = re.compile(r'^\s*[【\[](参考素材职责|一句话概述|全局补充)[】\]]\s*$|^\s*【具体情节】\s*$|^\s*\[阶段\s*\d', re.M)
CLIP = re.compile(r'^#{1,6}\s+Clip\s+([1-9]\d*-[1-9]\d*)(?=\s|[｜|]|$)', re.I)
INBLOCK_CLIP_TITLE = re.compile(r'^Clip\s+([1-9]\d*-[1-9]\d*)\s*[｜|]\s*\S[^\n]*$', re.I)
NUMBER = r'(?:\d+(?:\.\d+)?)'
# Segment head inside [具体情节]:  1s-4s｜切至双人中景｜视场角47° (or 微距 / 非光学画幅 for 2D/macro)
SEGMENT = re.compile(
    rf'^\s*({NUMBER})\s*s\s*-\s*({NUMBER})\s*s\s*[｜|]\s*([^｜|\n]+?)\s*[｜|]'
    r'\s*(?:视场角\s*(\d+)\s*°|(微距|非光学(?:画幅|透视)|2D平面))\s*$', re.M)
TIME_LOOSE = re.compile(rf'^\s*{NUMBER}\s*s?\s*[-–—~～至]\s*{NUMBER}\s*(?:s|秒)', re.M)
TIME = re.compile(rf'^\s*({NUMBER})\s*s\s*-\s*({NUMBER})\s*s\s*[｜|]', re.M)
# '对白' is parsed only to report it: dialogue belongs in [声音].
# '运镜' is the recommended standalone camera-motion line (legacy prompts may fold motion into '摄影').
SEGMENT_FIELDS = ('摄影', '运镜', '演出', '互动', '声音', '对白')
REQUIRED_FIELDS = ('摄影', '演出')
FOV_ANCHORS = {180, 107, 84, 63, 47, 29, 18, 12, 8}
# Longest/most-specific first so 过肩特写/过肩近景/极特写/中近景 are classified accurately.
SIZE_RANK = [('极特写', 7), ('大特写', 7), ('大远景', 0), ('大全景', 1), ('中全景', 2),
             ('过肩特写', 6), ('过肩近景', 5), ('中近景', 4), ('过肩', 4),
             ('特写', 6), ('插入', 6), ('远景', 0), ('全景', 1), ('中景', 3), ('近景', 5)]
DURATION = re.compile(
    rf'(?:时长|duration)\s*[:：]\s*({NUMBER})\s*(?:秒|s)(?![A-Za-z])', re.I)
# Explicit outside-fence exemptions for 0s-1s slate (e.g. start_image Hero Keyframe, video_edit/extension, sleeping/underwater/suspense)
SLATE_EXEMPT_RE = re.compile(
    r'打板豁免\s*[:：]\s*([^\n。；]+)'
    r'|(?:模式|mode)\s*[:：]\s*(?:video_edit|video_extension)\b'
    r'|首帧锁图|start_image\s*[:：=]',
    re.I,
)
STILLNESS_EXEMPT_RE = re.compile(r'静默留白豁免\s*[:：]\s*([^\n。；]+)')
# Higgsfield/Dreamina bracket syntax: {dialogue}, <sound effect>, (music).
DIALOGUE = re.compile(r'\{([^{}\n]*)\}')
LEGACY_DIALOGUE = re.compile(r'「[^「」]*」')
SFX = re.compile(r'<([^<>\n]+)>')
VOICE_IN_SFX_RE = re.compile(
    r'(?:男声|女声|人声|童声|老者声|话音|说话声|念白|台词|辩解声|质问声|语速|嗓音|开口说|低声说|冷声说)'
)
MUSIC = re.compile(r'[（(]([^）)\n]*)[）)]')
MUSIC_KEYWORDS = re.compile(r'music|score|song|melody|BGM|音乐|配乐|旋律|器乐|弦乐|管乐|鼓乐|歌声|清唱|哼唱', re.I)
DIEGETIC_MUSIC_RE = re.compile(r'戏内|实景|画内|清唱|弹奏|吟唱|吹奏')
NO_DIALOGUE = '本段无对白（设计）'
# Dialogue line inside [声音]:  6s-9s｜母亲放柔声音说：{You can let go now.}
AUDIO_LINE = re.compile(
    rf'^\s*({NUMBER})\s*s\s*-\s*({NUMBER})\s*s\s*[｜|]\s*([^：:\n{{}}]+?)\s*[:：]\s*\{{([^{{}}\n]*)\}}\s*[。.]?\s*$', re.M)
# The positioning-second vocalisation (Hell Grind "hm"), written {Hm.}.
HM = re.compile(r'^\s*h+m+[.。!！]?\s*$', re.I)
PEOPLE = re.compile(r'^\s*只有\s*(\d+)\s*人', re.M)
FENCE = re.compile(r'^\s*(`{3,}|~{3,})([^\n]*)$')
MAX_CLIP_DURATION = Decimal(30)


@dataclass
class ClipText:
    name: str
    body: str
    metadata: str


def outside_clip_starts(text: str) -> list[tuple[int, str]]:
    starts = []
    fence = None
    offset = 0
    for line in text.splitlines(keepends=True):
        match = FENCE.match(line.rstrip('\r\n'))
        if match:
            marker, info = match.groups()
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not info.strip():
                fence = None
        elif fence is None:
            match = CLIP.match(line)
            if match:
                starts.append((offset, match.group(1)))
            elif re.match(r'^#{1,6}\s+Clip\b', line, re.I):
                raise ValueError('Clip 标题须使用正整数批-序，如 # Clip 1-1｜片段名')
        offset += len(line)
    if fence is not None:
        raise ValueError('代码围栏未闭合')
    return starts


def unwrap(name: str, text: str) -> ClipText:
    blocks, metadata, lines = [], [], []
    fence = None
    for line in text.splitlines(keepends=True):
        match = FENCE.match(line.rstrip('\r\n'))
        if match and fence is None:
            marker, info = match.groups()
            if info.strip().lower() not in ('', 'text', 'plaintext', 'txt'):
                raise ValueError(f'{name}: 只支持 text/plaintext/txt 或无语言的文本围栏')
            fence = marker
            lines = []
        elif match and fence and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) and not match.group(2).strip():
            blocks.append(''.join(lines))
            fence = None
        elif fence:
            lines.append(line)
        else:
            metadata.append(line)
    if fence:
        raise ValueError(f'{name}: 代码围栏未闭合')
    if len(blocks) > 1:
        raise ValueError(f'{name}: 每个 Clip 只接收一个提示词复制块，请分开检查其他交付物')
    if blocks:
        return ClipText(name, blocks[0], ''.join(metadata))
    # Unfenced studio text still has block-external title/settings metadata.
    first = next((m for m in BLOCK.finditer(text) if block_name(m.group(1)) in BLOCK_ORDER), None)
    if first is None:
        return ClipText(name, text, '')
    head = text[:first.start()]
    # Only title/settings metadata may sit above an unfenced prompt.
    stray = [l for l in head.splitlines() if l.strip() and not re.match(
        r'^\s*(#|时长|画幅|分辨率|模型|模式|平台|Model|Duration|Resolution|Aspect|Mode|Platform)', l, re.I)]
    if stray:
        return ClipText(name, text, '')
    return ClipText(name, text[first.start():], head)


def parse_clips(text: str) -> list[ClipText]:
    starts = outside_clip_starts(text)
    if not starts:
        return [unwrap('单片段', text)]
    if len({name for _, name in starts}) != len(starts):
        raise ValueError('Clip 编号重复')
    # A leading preamble must not hide an unlabelled prompt.
    if re.search(r'(?m)^\s*\[(?:参考资产|角色|生成目标|阶段)', text[:starts[0][0]]):
        raise ValueError('首个 Clip 标题前含未编号提示词，请单独检查')
    clips = []
    for index, (start, name) in enumerate(starts):
        end = starts[index + 1][0] if index + 1 < len(starts) else len(text)
        clips.append(unwrap(name, text[start:end]))
    return clips


def quote_errors(text: str) -> list[str]:
    inside = False
    for char in text:
        if char == '{':
            if inside:
                return ['台词括号嵌套或未闭合']
            inside = True
        elif char == '}':
            if not inside:
                return ['台词括号不配对']
            inside = False
    if inside:
        return ['台词括号未闭合']
    if any(not value.strip() for value in DIALOGUE.findall(text)):
        return ['存在空台词']
    return []


def block_name(label: str) -> str:
    return label.strip()


def split_blocks(body: str) -> list[tuple[str, str, str]]:
    """[(block name, raw label, content)] in order."""
    marks = list(BLOCK.finditer(body))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        out.append((block_name(m.group(1)), m.group(1), body[m.end():end].strip()))
    return out


def size_rank(size: str) -> int | None:
    low = size.lower()
    for word, rank in SIZE_RANK:
        if word in low:
            return rank
    return None


def check_clip(clip: ClipText, duration: Decimal | None = None) -> tuple[list[str], list[str]]:
    errors = quote_errors(clip.body)
    if duration is not None and duration > MAX_CLIP_DURATION:
        errors.append(f'声明时长 {duration}s 超过单个 Clip 硬上限30秒；须压缩或顺延到下一个 Clip')
    if LEGACY_HEADER.search(clip.body):
        errors.append('旧标题已停用：用 [参考资产] [角色] [道具] [场景] [动作与声音参考] [生成目标] [具体情节] [视觉风格] [镜头] [声音] [保持一致]；【】是 Dreamina 字幕括号')
        return errors, []
    if ENGLISH_LABELS.search(clip.body):
        errors.append('块标签用中文：[参考资产] [角色] [道具] [场景] [动作与声音参考] [生成目标] [具体情节] [视觉风格] [镜头] [声音] [保持一致]')
        return errors, []
    if LEGACY_DIALOGUE.search(clip.body):
        errors.append('台词不写「」，统一放在 [声音] 写为 “起s-止s｜说话人＋状态＋说：{Dialogue line}”')
    if re.search(r'【[^】]*】', DIALOGUE.sub('', clip.body)):
        errors.append('【】是 Dreamina 字幕括号，不可用于块标签或非字幕正文')
    blocks = split_blocks(clip.body)
    first_block = BLOCK.search(clip.body)
    leading = clip.body[:first_block.start()].strip() if first_block else clip.body.strip()
    if leading:
        m_title = INBLOCK_CLIP_TITLE.fullmatch(leading)
        if not m_title:
            errors.append('首个块之前有未归属内容')
        elif clip.name != '单片段' and m_title.group(1) != clip.name:
            errors.append(f'块内首行编号 Clip {m_title.group(1)} 与标题编号 Clip {clip.name} 不一致')
    names = [b[0] for b in blocks]
    unknown = [raw for name, raw, _ in blocks if name not in BLOCK_ORDER]
    if unknown:
        errors.append('未知块：' + '、'.join(f'[{u}]' for u in unknown) + '；可用块：' + ' → '.join(BLOCK_ORDER))
    for req in REQUIRED_BLOCKS:
        if req not in names:
            errors.append(f'缺少 [{req}] 块')
    order = [BLOCK_ORDER.index(n) for n in names if n in BLOCK_ORDER]
    if order != sorted(order):
        errors.append('块顺序须为：' + ' → '.join(BLOCK_ORDER))
    for name in set(names):
        if names.count(name) > 1:
            errors.append(f'[{name}] 重复出现')
    for name, raw, content in blocks:
        if not content:
            errors.append(f'[{raw}] 内容为空')
    if errors:
        return errors, []
    parts = {name: content for name, _, content in blocks}
    segments = split_segments(parts['具体情节'])
    errors.extend(segment_errors(parts['具体情节'], segments, duration))
    audio = parts['声音']
    lines = audio_lines(audio)
    if DIALOGUE.findall(clip.body) != [line['text'] for line in lines]:
        errors.append('台词 {…} 只写在 [声音] 的对白行 “起s-止s｜说话人＋状态＋说：{English line}”'
                      '（Higgsfield：动作描述里的台词会被演成行为）')
    end = segments[-1]['end'] if segments else Decimal(0)
    for line in lines:
        if not (0 <= line['start'] < line['end'] <= end):
            errors.append(f"对白行 {line['start']}s-{line['end']}s 超出 [具体情节] 时间轴 0s-{end}s")
    positioning = [line for line in lines if HM.match(line['text']) and line['start'] == 0]
    dialogue = [line['text'] for line in lines if line not in positioning]
    people = PEOPLE.search(parts.get('角色', ''))
    slate_exempt = bool(SLATE_EXEMPT_RE.search(clip.metadata))
    if people and int(people.group(1)) >= 1 and segments and not slate_exempt:
        if not positioning:
            errors.append('有人物的 Clip 默认第一秒是定位秒，须在 [声音] 写一声 hm：'
                          f"“0s-{segments[0]['end']}s｜<名字>轻声：{{Hm.}}”，用来锁定人物站位"
                          '（首帧锁图/编辑延伸/昏迷静默/局部特写/悬疑遮挡可在块外声明“打板豁免：<理由>”）')
        elif positioning[0]['end'] != segments[0]['end']:
            errors.append(f"定位 hm 的时间段须与第一段 0s-{segments[0]['end']}s 一致")
    if people and int(people.group(1)) == 0 and positioning:
        errors.append('只有 0 人的 Clip 没有人能发出定位 hm，删掉这一行')
    sfx_ok = [x for seg in segments for line in seg['fields'].get('声音', []) for x in SFX.findall(line)]
    if SFX.findall(clip.body) != sfx_ok:
        errors.append('音效 <…> 只写在 [具体情节] 各段的 “声音：” 行')
    for seg in segments:
        for line in seg['fields'].get('声音', []):
            for sfx_text in SFX.findall(line):
                hit = VOICE_IN_SFX_RE.search(sfx_text)
                if hit:
                    errors.append(
                        f"{seg['start']}s-{seg['end']}s 声音：<> 混写了人声/对白描述（“{hit.group(0)}”）："
                        '声音：<> 仅写纯环境声与物理动作/呼吸音效，人声与语气只写在 [声音] 对白行'
                    )
    if not dialogue and NO_DIALOGUE not in audio:
        errors.append(f'无对白片段须在 [声音] 写“{NO_DIALOGUE}”')
    if dialogue and NO_DIALOGUE in audio:
        errors.append('既有台词又声明无对白')
    lang_match = re.search(r'对白语言\s*[:：]\s*([^\n。；，,.;]+)', audio)
    if dialogue and not lang_match:
        errors.append('有台词时 [声音] 须写 “对白语言：英语。”（或实际对白语言，如“对白语言：中文。”）')
    declared_lang = lang_match.group(1).strip() if lang_match else '英语'
    allows_cjk = bool(re.search(r'中文|汉语|普通话|粤语|国语|日语|韩语|Chinese|Japanese|Korean', declared_lang, re.I))
    if not allows_cjk and any(re.search(r'[\u4e00-\u9fff]', line) for line in dialogue):
        lang_label = '英文' if re.search(r'英|English', declared_lang, re.I) else declared_lang
        errors.append(f'已声明{lang_label}对白：{{…}} 内不写中文（中文对白项目请在 [声音] 声明“对白语言：中文。”）')
    audio_no_dialogue = DIALOGUE.sub('', audio)
    music = [m for m in MUSIC.findall(audio_no_dialogue) if MUSIC_KEYWORDS.search(m)]
    if any(re.search(r'\bno\b|无|不要|没有|silence', m, re.I) for m in music):
        errors.append('静音不写进 () 音乐括号：() 是音乐通道；在 [声音] 末尾写 NO BGM')
    has_no_bgm = bool(re.search(r'\bNO\s+BGM\b', audio_no_dialogue, re.I))
    non_diegetic_music = [m for m in music if not DIEGETIC_MUSIC_RE.search(m)]
    if has_no_bgm and non_diegetic_music:
        errors.append('[声音] 同时声明 NO BGM 与配乐 ()，请二选一（戏内实景清唱/演奏请写明“戏内/实景”）')
    if not has_no_bgm and not music:
        errors.append('[声音] 须写 NO BGM（或用 () 写用户要求的音乐）')
    consistency = parts['保持一致']
    if '无字幕' not in consistency or '无水印' not in consistency:
        errors.append('[保持一致] 须写 “无字幕、无水印。”')
    if re.search(r'^\s*(?:模型|画幅|时长|分辨率|model|duration|resolution|aspect ratio)\s*[:：]', clip.body, re.M | re.I):
        errors.append('平台设置应写在复制块外')
    voice = re.compile(r'(?:固定声线|音色描述|音色|Voice Description|Vocal profile|Voice)\s*[:：]', re.I)
    for name in ('生成目标', '具体情节', '视觉风格', '镜头', '保持一致'):
        if voice.search(parts[name]):
            errors.append(f'音色描述不放 [{name}]：@ 已建资产的音色随资产承载，不重复；无参考人物的音色写在 [角色]')
    errors.extend(readability_errors(clip.body, parts, segments))
    return errors, dialogue


def audio_lines(audio: str) -> list[dict]:
    """Timed dialogue lines in [声音]: [{start, end, speaker, text}]."""
    return [dict(start=Decimal(m.group(1)), end=Decimal(m.group(2)), speaker=m.group(3).strip(), text=m.group(4))
            for m in AUDIO_LINE.finditer(audio)]


def split_segments(scene: str) -> list[dict]:
    """[{start, end, size, fov, move, head, fields{name: [lines]}, end_state, raw}]"""
    heads = list(TIME.finditer(scene))
    out = []
    for i, m in enumerate(heads):
        line_end = scene.find('\n', m.end())
        line_end = len(scene) if line_end < 0 else line_end
        head = scene[m.start():line_end].strip()
        start_of_line = scene.rfind('\n', 0, m.end()) + 1
        head = scene[start_of_line:line_end].strip()
        body_end = heads[i + 1].start() if i + 1 < len(heads) else len(scene)
        body = scene[line_end:body_end].strip()
        full = SEGMENT.match(head)
        fields, end_state = {}, None
        for line in body.splitlines():
            line = line.strip()
            if not line:
                continue
            f = re.match(r'^(摄影|运镜|演出|互动|声音|对白)\s*[:：]\s*(.*)$', line)
            e = re.match(r'^→\s*结束\s*[:：]\s*(.*)$', line)
            if f:
                fields.setdefault(f.group(1), []).append(f.group(2))
            elif e:
                end_state = e.group(1)
            else:
                fields.setdefault('_stray', []).append(line)
        move_lines = fields.get('运镜') or fields.get('摄影', [])
        fov_val = int(full.group(4)) if (full and full.group(4)) else None
        out.append(dict(start=Decimal(m.group(1)), end=Decimal(m.group(2)),
                        size=full.group(3) if full else '', fov=fov_val,
                        non_optical=bool(full and full.group(5)),
                        move=' '.join(move_lines) if full else '', head=head, full=bool(full),
                        fields=fields, end_state=end_state, raw=body))
    return out


def segment_errors(scene: str, segments: list, duration) -> list[str]:
    errors = []
    if not segments:
        errors.append('[具体情节] 缺少时间段，如 “0s-1s｜双人全景｜视场角84°”')
        return errors
    if scene[:TIME.search(scene).start()].strip():
        errors.append('[具体情节] 首个时间段前有未分配内容')
    if TIME_LOOSE.search(scene) and len(TIME_LOOSE.findall(scene)) != len(segments):
        errors.append('[具体情节] 含无法解析的时间段：段头须为 “1s-4s｜景别｜视场角47°”')
    previous = Decimal(0)
    for seg in segments:
        label = f"{seg['start']}s-{seg['end']}s"
        if not seg['full']:
            errors.append(f'{label}：段头须为 “{label}｜景别｜视场角N°”（微距/2D非光学可用“微距”或“非光学画幅”）')
            previous = seg['end']
            continue
        if seg['start'] != previous:
            errors.append(f'{label}：时间轴有缺口/重叠或未从0开始（应接 {previous}s）')
        if seg['end'] <= seg['start']:
            errors.append(f'{label}：结束时间必须大于开始时间')
        if seg['end'] > MAX_CLIP_DURATION:
            errors.append(f'{label}：时间轴超过单个 Clip 硬上限30秒；须压缩或顺延到下一个 Clip')
        if size_rank(seg['size']) is None:
            errors.append(f"{label}：景别 “{seg['size']}” 不是标准景别（远景/全景/中景/中近景/近景/特写…）")
        if not seg.get('non_optical') and seg['fov'] not in FOV_ANCHORS:
            errors.append(f"{label}：视场角{seg['fov']}° 不在锚点内（180/107/84/63/47/29/18/12/8°）")
        for name in REQUIRED_FIELDS:
            if name not in seg['fields']:
                errors.append(f'{label}：缺少 “{name}：” 行')
        for name, values in seg['fields'].items():
            if name != '_stray' and (len(values) != 1 or not values[0].strip()):
                errors.append(f'{label}：{name}行须非空且只出现一次')
        # Internal cuts carry their results in the performance; only the Clip tail
        # requires a separate state line. Optional internal bridge states remain valid.
        if seg is segments[-1] and not (seg['end_state'] or '').strip():
            errors.append(f'{label}：Clip 最后一个时间段须以非空的 “→ 结束：” 收尾')
        elif seg['end_state'] is not None and not seg['end_state'].strip():
            errors.append(f'{label}：可选的 “→ 结束：” 行须非空')
        if '对白' in seg['fields']:
            errors.append(f'{label}：台词不写在段内；移到 [声音]：“{label}｜说话人＋状态＋说：{{Dialogue line}}”，'
                          '段内 演出 只写看得见的说话动作（张口、气息、姿态）')
        if seg['fields'].get('_stray'):
            errors.append(f"{label}：有未归类的行 “{seg['fields']['_stray'][0][:16]}…”；只用 摄影/运镜/演出/互动/声音 与 → 结束")
        previous = seg['end']
    if duration is not None and previous != duration:
        errors.append(f'时间轴终点 {previous}s 与声明时长 {duration}s 不符')
    return errors


def _norm_dialogue_join(parts: list[str]) -> str:
    joined = re.sub(r'\s+', ' ', ' '.join(p.strip() for p in parts if p.strip())).strip()
    joined = re.sub(r'(?<=[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef])\s+(?=[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef])', '', joined)
    return re.sub(r'\s*—\s*', '—', joined)


def _is_lossless_ordered_split(expected_lines: list[str], actual_lines: list[str]) -> bool:
    """True when actual_lines splits expected_lines across shot cuts with zero word/punctuation drift."""
    idx = 0
    total = len(actual_lines)
    for exp in expected_lines:
        target = _norm_dialogue_join([exp])
        if idx >= total:
            return False
        buf: list[str] = []
        matched = False
        while idx < total:
            buf.append(actual_lines[idx])
            idx += 1
            cur = _norm_dialogue_join(buf)
            if cur == target:
                matched = True
                break
            if len(cur) > len(target) + 2:
                return False
        if not matched:
            return False
    return idx == total


def check_document(text: str, duration: Decimal | None = None,
                   dialogue_source: str | None = None) -> tuple[list[str], int]:
    clips = parse_clips(text)
    if duration is not None and len(clips) != 1:
        raise ValueError('--duration 仅用于单 Clip；多 Clip 在各自复制块外声明时长')
    failures, actual = [], []
    for clip in clips:
        declared = {Decimal(value) for value in DURATION.findall(clip.metadata)}
        if len(declared) > 1:
            raise ValueError(f'{clip.name}: 块外时长声明冲突')
        expected = next(iter(declared), None)
        if duration is not None:
            if expected is not None and duration != expected:
                raise ValueError(f'{clip.name}: --duration 与块外时长声明冲突')
            expected = duration
        if expected is not None and (not expected.is_finite() or expected <= 0):
            raise ValueError('时长必须是有限正数')
        errors, lines = check_clip(clip, expected)
        failures.extend(f'{clip.name}: {error}' for error in errors)
        actual.extend(lines)
    if dialogue_source is not None:
        # Truth documents (scripts) may keep 「」; normalise to the prompt's {} form.
        dialogue_source = re.sub(r'「([^「」]*)」', r'{\1}', dialogue_source)
        source_errors = quote_errors(dialogue_source)
        if source_errors:
            raise ValueError('对白真值稿：' + '；'.join(source_errors))
        expected_lines = DIALOGUE.findall(dialogue_source)
        if not expected_lines and NO_DIALOGUE not in dialogue_source:
            raise ValueError('真值稿无「台词」，须提供同范围台词或显式无对白标记')
        wanted, got = Counter(expected_lines), Counter(actual)
        if wanted != got and not _is_lossless_ordered_split(expected_lines, actual):
            for value, count in (wanted - got).items():
                failures.append(f'对白缺失 {count} 次：「{value}」')
            for value, count in (got - wanted).items():
                failures.append(f'对白新增/重复 {count} 次：「{value}」')
        elif wanted == got and actual != expected_lines and not _is_lossless_ordered_split(expected_lines, actual):
            failures.append('对白顺序与真值稿不一致：保留原台词顺序，不擅自调换先后')
    return failures, len(clips)


def positive_duration(value: str) -> Decimal:
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError('时长须为数字') from None
    if not parsed.is_finite() or parsed <= 0:
        raise argparse.ArgumentTypeError('时长必须是有限正数')
    return parsed


# Higgsfield / Dreamina Seedance 2.5 model-readability rules
# (references/compiler/template-general-director-2-5.md § 模型可读性).
HANDLE = re.compile(r'(?<![A-Za-z0-9._%+-])@[^\s，。；、：:,;.（）()「」【】\[\]{}<>｜|]+?(?=对应|[\s，。；、：:,;.（）()「」【】\[\]{}<>｜|]|$)')
META_TERMS = re.compile(
    r'镜头\s*\d+|落幅|起幅|(?<![低高平])机位(?!于)|关系中景|关系全景|关系近景|省略[^，。；]{0,12}|'
    r'承接[^，。；]{0,8}|完成后才|确认(?:画稿|设定|样片|布局|方案)[^，。；]{0,10}才|本镜|上一镜|下一镜|前一段|上一段|'
    r'同上|如前|承上|见上文|Clip\s*\d+-\d+|第\s*\d+\s*批|(?i:as above|previous shot|previous clip|same as before)')
CUT_LOCK = re.compile(r'只在指定处切镜，镜头不会自行切换')


def asset_header_errors(parts: dict, names: list[str]) -> list[str]:
    """Fixed first block, one declaration per line, no handles in later blocks."""
    errors = []
    if names and names[0] != '参考资产':
        errors.append('[参考资产] 必须是复制正文第一个块，不能藏在角色或情节之后')
    header = parts.get('参考资产', '')
    found = []
    for line in header.splitlines():
        if not line.strip():
            continue
        handles = HANDLE.findall(line)
        if not handles:
            if line.strip() != '本段无参考资产。':
                errors.append('[参考资产] 每行以 @ 开头，写“@资产 对应 名称。”；无参考写“本段无参考资产。”')
            continue
        if len(handles) != 1 or not re.fullmatch(
                r'\s*@[^\s，。；、：:,;.（）()「」【】\[\]{}<>｜|]+\s*对应\s*[^@\n。；｜|]+。[^@\n]*', line):
            errors.append('[参考资产] 每行必须以 @资产 开头，写“@资产 对应 名称。本段状态/参考用途：…”；不加类型前缀或第二个标签')
        found.extend(handles)
    if len(found) != len(set(found)):
        errors.append('[参考资产] 同一 @资产 只列一次，不重复添加槽位')
    if found and '本段无参考资产。' in header:
        errors.append('[参考资产] 既有资产映射又声明无参考')
    for name, content in parts.items():
        if name == '参考资产':
            continue
        handles = HANDLE.findall(content)
        if handles:
            errors.append(f'[{name}] 出现素材调用名 {handles[0]}：@ 只放在开头 [参考资产]，其余块用名称')
    return errors


def mapped_names(header: str) -> list[str]:
    """Names mapped by '@资产 对应 名称。' lines (established assets)."""
    return [m.group(1).strip() for m in re.finditer(r'^\s*@\S+?\s*对应\s*([^@\n。；｜|]+)。', header, re.M)]


def cast_names(chars: str) -> list[str]:
    """Names listed after '只有 N 人，不出现其他人：'."""
    m = re.search(r'^\s*只有\s*\d+\s*人[^：:\n]*[：:]\s*([^\n。]+)', chars, re.M)
    if not m:
        return []
    raw = re.sub(r'[（(][^）)]*[）)]', '', m.group(1))
    return [n.strip() for n in re.split(r'[、，,]|\s+[和与及]\s+', raw) if n.strip()]


ASSET_RESTATE = re.compile(r'介绍\s*[:：]|身高\s*\d|体长|翼展|音色\s*[:：]|Voice\s*[:：]', re.I)
GAZE_AT = '(?:与|和|跟)\\s*{n}\\s*对视|(?:看向|看着|望向|盯着|注视)[^，。；]{{0,8}}{n}|(?:目光|视线)[^，。；]{{0,6}}(?:停在|落在|回到|锁在|对上)[^，。；]{{0,4}}{n}'


def asset_restatement_warnings(text: str) -> list[str]:
    """@ means the asset already exists; asset lines carry only state and reference use."""
    warnings = []
    for clip in parse_clips(text):
        header = next((c for n, _, c in split_blocks(clip.body) if n == '参考资产'), '')
        for line in header.splitlines():
            hit = ASSET_RESTATE.search(line) if line.lstrip().startswith('@') else None
            if hit:
                handle = HANDLE.findall(line)[0]
                warnings.append(f'{clip.name}: [参考资产] {handle} 重复资产信息（“{hit.group(0)}”）；@ 表示资产已建立，身份/外观/身高/体长/音色由资产承载，资产行只写本段状态与参考用途')
    return warnings


def offscreen_gaze_warnings(text: str) -> list[str]:
    """Single-person shots: eye contact is cut together, not acted with someone off screen."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        names = cast_names(blocks.get('角色', ''))
        if len(names) < 2:
            continue
        for seg in split_segments(blocks.get('具体情节', '')):
            if not seg['full']:
                continue
            framed = ' '.join(seg['fields'].get('摄影', []))
            acted = ' '.join(seg['fields'].get('演出', []) + seg['fields'].get('互动', []) + [seg['end_state'] or ''])
            for name in names:
                if name in framed:
                    continue
                if re.search(GAZE_AT.format(n=re.escape(name)), acted):
                    warnings.append(f"{clip.name} {seg['start']}s-{seg['end']}s: {name} 不在本镜画面中，却写了与其对视/注视；单人镜头只写视线落在画面哪一侧镜头外、偏高或偏低，对视靠两镜剪辑完成")
                    break
    return warnings


def readability_errors(body: str, parts: dict, segments: list) -> list[str]:
    errors = asset_header_errors(parts, list(parts))
    prose = DIALOGUE.sub('', '\n'.join([parts['生成目标'], parts['具体情节'], parts['视觉风格'], parts['镜头'],
                       parts['声音'], parts['保持一致']]))
    hits = META_TERMS.findall(prose)
    if hits:
        kinds = list(dict.fromkeys(re.sub(r'\d+', 'N', re.sub(r'^(省略|承接|确认).*', r'\1…', h)) for h in hits))
        errors.append(f'正文含模型读不懂的编辑/元语言 {len(hits)} 处：' + '、'.join(kinds) + '；改写为画面上可见的动作与结束状态')
    has_cut = any(re.search(r'切至|切到|切回|硬切|反打|甩镜', seg['size']) for seg in segments)
    if has_cut and not CUT_LOCK.search(parts['镜头']):
        errors.append('有切镜时 [镜头] 须写 “只在指定处切镜，镜头不会自行切换。”')
    clause = re.compile(r'[。；，,.;]')
    # Plot = action, expression and listener lines; positions/light may be restated
    # in [保持一致] (Higgsfield's Maintain Consistency repeats spatial direction).
    stage_clauses = {c.strip() for seg in segments
                     for name in ('演出', '互动') for line in seg['fields'].get(name, [])
                     for c in clause.split(line) if len(c.strip()) >= 6}
    repeated = [c for c in clause.split(parts['保持一致'] + '\n' + parts['视觉风格'])
                if len(c.strip()) >= 6 and c.strip() in stage_clauses]
    if repeated:
        errors.append(f'[视觉风格]/[保持一致] 复述具体情节内容：“{repeated[0].strip()[:20]}…”')
    chars = parts.get('角色', '')
    count = re.search(r'^\s*只有\s*(\d+)\s*人', chars, re.M)
    if chars and not count:
        errors.append('[角色] 首行须写人数：“只有 N 人，不出现其他人：…”')
    people = int(count.group(1)) if count else 0
    # @ means an established asset: its height lives in the asset, not the prompt.
    mapped = set(mapped_names(parts.get('参考资产', '')))
    listed = cast_names(chars)
    unmapped = [n for n in listed if n not in mapped] if listed else None
    need = people if unmapped is None else min(people, len(unmapped))
    if people >= 2 and need and len(re.findall(r'身高\s*\d{3}\s*cm', chars + '\n' + parts.get('参考资产', ''))) < need:
        errors.append(f'[角色] 写了 {people} 人，其中 {need} 人无参考资产，须在 [角色] 给无参考人物写身高（cm），防止身高趋同；@ 已建资产的身高由资产承载，生物不算人数')
    if '场景' in parts and '场景只含参考所示内容' not in parts['场景']:
        errors.append('[场景] 须写 “场景只含参考所示内容，不增加家具或房间。”')
    return errors


# Clip boundary isolation (narrative-planning.md § Clip 边界隔离). WARN only:
# literal checks have false positives; cuttability needs the rough cut.
MOVING_TAIL = re.compile(r'正在|推近|推进|拉远|后拉|跟随|跟拍|追随|环绕|横移|摇向|摇到|甩向|升起|俯冲|加速|冲向|奔跑|转身|走出|出画|离开画面|仍在说|未说完|余音|手持')
STILL_TAIL = re.compile(r'停住|静止|定格|站定|坐定|稳住|收稳|定镜|镜稳|镜头停|不动|停在|固定')
ANGLE_CHANGE = re.compile(r'反打|过肩|换角度|另一侧|对面|俯拍|仰拍|侧面|背后|跳时|换场')
STATE_WORDS = re.compile(r'站|坐|蹲|跪|躺|位于|画面[左右中]|在[^，。]{0,8}(前|后|旁|边|左|右|中央|上)|面向|朝向|握|持|手')


def beat_texts(clip: ClipText) -> list[tuple[str, str, str]]:
    """[(shot size, camera move, segment text)] per segment."""
    scene = next((c for n, _, c in split_blocks(clip.body) if n == '具体情节'), '')
    return [(seg['size'], seg['move'], seg['raw']) for seg in split_segments(scene)]


def shot_size(size: str) -> str | None:
    return size if size_rank(size) is not None else None


# Camera move size and its minimum sensible duration (Higgsfield camera guide:
# "slow dolly push from medium shot to tight close-up over 8 seconds";
# micro-moves "10–15 cm over 7 seconds"). Starting heuristics, WARN only.
CAMERA_MOVES = [
    (re.compile(r'微推|微拉|轻推|轻拉'), Decimal(2), '微推/微拉'),
    (re.compile(r'急推|急拉|骤推|骤拉|甩镜'), Decimal(1), '急推/甩镜'),
    (re.compile(r'环绕|绕拍|弧线|弧形|子弹时间'), Decimal(4), '环绕'),
    (re.compile(r'升降|升起|升高|拉升|抬升|升镜|下降|俯冲|摇臂'), Decimal(5), '升降/揭示'),
    (re.compile(r'FPV|穿行|穿梭|穿越'), Decimal(3), '穿行/FPV'),
    (re.compile(r'横移|跟拍|(?<!焦点)跟随|平移|追拍|前导|后退跟拍|同步后退|滑轨|侧跟'), Decimal(2), '横移/跟拍'),
    (re.compile(r'推近|推进|拉远|后拉|前推|缓推|缓拉|滑动变焦|希区柯克变焦'), Decimal(2), '推拉'),
    (re.compile(r'手持|绑身|Snorricam', re.I), 0, '手持'),
    (re.compile(r'摇镜|横摇|竖摇'), Decimal(1), '摇镜'),
    (re.compile(r'固定|定镜|(?<!焦点)锁定'), 0, '固定'),
]
NEGATED_MOVE = re.compile(
    r'(?:不|无|没有|非)(?:推近|推进|拉远|后拉|前推|环绕|绕拍|横移|跟拍|跟随|升降|升起|升高|拉升|抬升|俯冲|穿行|穿梭|摇镜|手持)'
)
ORBIT_180 = re.compile(r'(?:1[2-9]\d|[23]\d\d)\s*°|半圈|整圈|一圈')
NON_FLAT_CAMERA = re.compile(
    r'仰拍|仰角|俯拍|俯角|低机位|低位|高机位|高位|贴地|虫视|顶拍|鸟瞰|航拍|倾斜|荷兰角|斜角|鱼眼|第一人称|主观视角|\bPOV\b|绑身|Snorricam|子弹时间|过肩|框中框|前景遮挡|移焦|转焦|跟焦',
    re.I,
)
CAMERA_CONFLICTS = [('推近', '横摇'), ('环绕', '摇镜'), ('固定', '手持'), ('固定', '推近'), ('竖摇', '推近')]
SEQUENTIAL_CAMERA = re.compile(
    r'先[^。；]{0,20}(?:再|随后|接着|然后)'
    r'|(?:后|最后|停住|稳住)[^。；]{0,12}(?:固定|推近|推进|后拉|手持)'
    r'|前\s*\d+(?:\.\d+)?\s*秒[^。；]{0,24}(?:固定|不动|静止|定镜)[^。；]{0,24}(?:第\s*\d|随后|再|接着|才)'
)
CAMERA_MEASURE = re.compile(r'\d+(?:\.\d+)?\s*(?:秒|cm|厘米|米|m\b|km/h|°)')
CAMERA_PHYSICAL_MEASURE = re.compile(r'\d+(?:\.\d+)?\s*(?:cm|厘米|米|m\b|km/h|°|度)|半圈|整圈|一圈')
CAMERA_STATIC_SPEC = re.compile(
    r'(?:俯角|仰角|视场角|焦距|离地|距[^\s，。；]{1,6}|贴[^\s，。；]{1,6}|高于[^\s，。；]{1,6}|上方|高度|低位|高位)(?:低位约|高位约|约|为|在)?\s*\d+(?:\.\d+)?\s*(?:cm|厘米|米|m\b|°|度)'
)
RACK_FOCUS_RE = re.compile(r'移焦|转焦|拉焦|焦点从[^，。；]{1,24}(?:移|切|拉|转)向')
RACK_FOCUS_TRIGGER = re.compile(
    r'第\s*\d|\d+(?:\.\d+)?\s*(?:s|秒)|前\s*\d|后\s*\d|随后|接着|看到|看见|听到|停住后|落定后|'
    r'随[^，。；]{1,12}(?:时|后|转|移|爬|挪|看|抬|低|停|伸|递|落)|(?:时|后)(?:平稳|缓慢|迅速|立刻)?(?:移焦|转焦|拉焦|移向|转向)'
)
EXPRESSION_CUES = re.compile(r'眼|瞳|睫|眉|嘴|唇|下颌|下巴|鼻|呼吸|喉|吞咽|脸颊|面颊|额|手指|指尖|拳|肩|眼眶|泪')
CLOSE = 5  # rank of 近景 and tighter
LAYOUT_WORDS = re.compile(r'前景|中景|背景|远处|近处|画面[左右上下中]|左侧|右侧|左下|右下|左上|右上|中央|上方|下方|身后|后方|前方')
ACTION_DETAIL = re.compile(r'\d+(?:\.\d+)?\s*(?:秒|cm|厘米|mm|米|km/h|°|次|下)|先|随后|然后|接着|再')
BOILERPLATE_CRAFT = re.compile(r'本段实际接触声|所在空间的连续环境声|焦点跟随本段主体|近层为主体，后层保留动作所需通路与地标')
NEGATIVE_BAN_RE = re.compile(r'不出现|不能把|不要把|不得出现|不从[^，。；]{1,8}发光|不缩成|不缩水|不把[^，。；]{1,10}(?:冻|推|拍|改)|不展示[^，。；]{1,8}外露|没有后脑|绝不|切勿')
UNREALIZED_INTENT_RE = re.compile(
    r'正欲|意欲|欲喷|欲发|欲射|欲刺|蓄势欲|险些|差点|几乎要|随时可能|即将扣(?:下|动)'
)
METAPHOR_CONTACT_RE = re.compile(
    r'(?:弩箭|短箭|箭尖|箭簇|枪口|炮口|刀尖|剑尖|矛尖|目光|视线)[^，。；\n]{0,12}(?:钉住|钉向|钉死|刺穿|扎进|贯穿)'
)
COUNTERFACTUAL_HAZARD_RE = re.compile(
    r'(?:无|未|没有|绝无|并无|尚未)(?:任何|半点)?(?:箭伤|中箭|刀伤|枪伤|火柱|明火|火焰|喷火|发射|离弦|扣扳机|扣动|扣下|流血|新伤|伤)'
)
LITERAL_ACTIVATION_BLOCKS = ('参考资产', '角色', '道具', '场景', '生成目标', '具体情节', '保持一致')


def literal_activation_warnings(text: str) -> list[str]:
    """Flag non-present-state phrasing that causes video diffusion models to literally render unwanted events."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        body_text = '\n'.join(blocks.get(name, '') for name in LITERAL_ACTIVATION_BLOCKS)
        body_text = DIALOGUE.sub('', body_text)
        intent_hits = list(dict.fromkeys(UNREALIZED_INTENT_RE.findall(body_text)))
        metaphor_hits = list(dict.fromkeys(METAPHOR_CONTACT_RE.findall(body_text)))
        counterfactual_hits = list(dict.fromkeys(COUNTERFACTUAL_HAZARD_RE.findall(body_text)))
        if intent_hits:
            warnings.append(
                f'{clip.name}: 字面视觉误触发风险（未发生意图词：“{"、".join(intent_hits[:4])}”）：'
                '视频模型会直接把“正欲/险些”之后的动作渲染出来；请改写为当下帧真实停驻的物理/机械构型'
            )
        if metaphor_hits:
            warnings.append(
                f'{clip.name}: 字面视觉误触发风险（接触隐喻瞄准词：“{"、".join(metaphor_hits[:4])}”）：'
                '视频模型易把“钉住/刺穿/扎进”字面画成物理命中或穿透；请改为几何指向表述（如“斜指向”“直锁”）'
            )
        if counterfactual_hits:
            warnings.append(
                f'{clip.name}: 字面视觉误触发风险（灾难反事实免责词：“{"、".join(counterfactual_hits[:5])}”）：'
                '否定前缀挡不住模型对“箭伤/发射/火柱/扣扳机”等灾难词的正向激活；请删去免责句，只写当下正常完好的正向物理态'
            )
    return warnings


GIANT_SCALE_DECL_RE = re.compile(
    r'肩高\s*(?:2\.[5-9]|[3-9]\d*(?:\.\d+)?)\s*米'
    r'|体长\s*(?:[4-9]|\d{2,})(?:\.\d+)?\s*米'
    r'|翼展\s*(?:[5-9]|\d{2,})(?:\.\d+)?\s*米'
    r'|高(?:约|达)?\s*(?:3\.[5-9]|[4-9]\d*(?:\.\d+)?)\s*米'
    r'|长(?:约|达)?\s*(?:[5-9]|\d{2,})(?:\.\d+)?\s*米[^，。；\n]{0,8}宽(?:约|达)?\s*(?:[3-9]|\d{2,})'
    r'|约为[^，。；\n]{1,12}身高[^，。；\n]{0,8}(?:1\.[5-9]|[2-9])\s*倍'
    r'|(?:1\.[5-9]|[2-9](?:\.\d+)?)\s*倍于(?:人|成年|站立)'
)
OPTICAL_SCALE_ANCHOR_RE = re.compile(
    r'(?:高过|高出|越过|压过|远高于|顶过)[^，。；\n]{0,12}(?:头顶|人头|人高|胸肩|肩顶|站立|成人|身躯|身高)'
    r'|(?:顶出|切出|溢出|直顶|直压|撑满|堵满|铺满|占满|横贯)[^，。；\n]{0,12}(?:画框|画面|上沿|顶缘|半幅|后景|背景)'
    r'|(?:如高墙|像高墙|城墙般|如巨墙|如巨塔|如小山)'
    r'|(?:巨龙|巨兽|巨笼|囚笼|巨塔|巨躯|龙首|顶梁|铁栅|巨翼)[^，。；\n]{0,12}(?:压顶|俯临)'
    r'|(?:龙首|龙颅|头颅|前肩|巨翼|翼膜|爪掌|躯体|笼顶|顶梁|门框|铁栅|巨躯)[^，。；\n]{0,14}(?:宽于|大于|高过|粗于|远大于|远宽于|高出|高逾)[^，。；\n]{0,10}(?:胸|肩|人|男|女|头|臂|腰|身)'
    r'|(?:人|两人|士兵|众兵)[^，。；\n]{0,8}(?:立于|站在|缩在|仅及|只及|不及)[^，。；\n]{0,12}(?:脚下|身下|影下|笼下|翼下|胸前|膝|半高|下缘)'
)


def optical_scale_anchor_warnings(text: str) -> list[str]:
    """Flag giant-entity clips that only state numeric dimensions in [场景] without frame-level optical anchors in [具体情节]."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        people_m = PEOPLE.search(blocks.get('角色', ''))
        if not people_m or int(people_m.group(1)) < 1:
            continue
        decl_text = '\n'.join(blocks.get(name, '') for name in ('参考资产', '道具', '场景'))
        if not GIANT_SCALE_DECL_RE.search(decl_text):
            continue
        scene_text = blocks.get('具体情节', '')
        if not OPTICAL_SCALE_ANCHOR_RE.search(scene_text):
            warnings.append(
                f'{clip.name}: 悬殊体量缺失画框光学尺度锚：[场景]声明了巨型数字尺寸/倍数，但 [具体情节] 未写出相对人体的画框几何参照'
                '（如顶梁高越人头切出画框上沿、巨笼如高墙横贯后景、龙首宽于人胸）；视频模型不识米制数字，易受“人＋笼/兽”先验将巨物缩成宠物尺码'
            )
    return warnings
ROUTINE_PROCEDURE_STEPS = re.compile(
    r'电梯|按键|刷卡|开车|停车|上车|下车|推门|关门|锁门|敲门|走廊|楼梯|前台|签字|盖章|递交|整理|收拾|打包|装袋|装盒|排队|打卡|'
    r'开机|关机|输入|输密码|敲键盘|点击|滑动|刷新|拨号|挂断|打印|复印|'
    r'倒水|泡茶|倒茶|冲咖啡|端杯|喝水|饮水|擦拭|清洗|摆放|摆好|叠好|卷纸|系绳|绑带|打结|封蜡|涂抹|滴蜡|盖印|压印|提印|点香|走出|步出|退场|散场|离席|磨刀|打磨|喂水|推入|推出|撤步|'
    r'阀门|仪表|校准|控制台|开关|按钮|拉杆|舱门|气闸|对接|装填|检查装备|搬运|装车|卸货|推车|拉绳|松绳|捆绳|绞盘|滑轮|导轨|底板|木楔|轮楔|轮挡|制动|插销|棘爪|落闸|落锁|锁扣|清场|整队|待命'
)
UNIVERSAL_DRAMATIC_TURNS = re.compile(
    r'眼泪|泪水|泪珠|流泪|哭喊|哭声|哽咽|发抖|颤抖|窒息|自责|愧疚|心碎|拥抱|亲吻|护住|挡风|挡在|惊醒|梦语|决绝|绝望|崩塌|崩溃|失控|剧痛|痛吼|惨叫|悲鸣|哀鸣|咆哮|怒吼|嘶吼|低吼|鼻吼|'
    r'背叛|威胁|逼问|质问|反压|反击|反扑|警告|底线|拒绝|摊牌|揭穿|发现|真相|秘密|证据|杀意|开火|射击|拔刀|拔剑|挥刀|挥砍|劈下|劈断|刺入|刺向|砍断|划开|划破|'
    r'撞碎|砸碎|砸断|撞击|猛跳|爆炸|起火|燃烧|火海|烈烟|火星|冰障|冰墙|结冰|坠落|摔砸|跪塌|扑向|扑击|合扑|袭来|贯穿|绷断|俯冲|破风|掀开|掀翻|逃跑|追击|伏击|突袭|围攻|挡住|阻路|抢夺|拖行|滑脱|拉远|分离|擦破|抠崩|仰摔|崩裂|撕裂|对峙|举矛|抬平|瞄准|飞跃|跃过|闪避|格挡|中弹|扑救'
)
QUIET_DRAMATIC_WEIGHT = re.compile(
    r'守望|依偎|轻蹭|轻贴|凝视|冷颤|缩紧|竖瞳|潜伏|切黑|留白|火光|红光|齐射|狙击|埋伏|心疼|歉疚|担忧|压迫|惊骇|震慑|死盯'
)


def procedural_filler_warnings(text: str) -> list[str]:
    """Flag 22-30s clips filled with routine procedure/transit or low-density stalling without turns."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        if not segs:
            continue
        end = segs[-1]['end']
        story = segs[1:] if segs[0]['end'] <= Decimal('1.5') else segs
        dial = [d for d in audio_lines(blocks.get('声音', '')) if not HM.match(d['text'])]
        dial_secs = sum((d['end'] - d['start']) for d in dial)
        proc_only = 0
        turn_segs = 0
        weight_segs = 0
        for seg in story:
            seg_text = ' '.join(seg['fields'].get('摄影', []) + seg['fields'].get('演出', []))
            has_turn = bool(UNIVERSAL_DRAMATIC_TURNS.search(seg_text))
            has_quiet = bool(QUIET_DRAMATIC_WEIGHT.search(seg_text))
            if has_turn:
                turn_segs += 1
            if has_turn or has_quiet:
                weight_segs += 1
            if ROUTINE_PROCEDURE_STEPS.search(seg_text) and not has_turn:
                proc_only += 1
        if end >= Decimal(22) and len(story) >= 6 and len(dial) <= 2 and proc_only >= 4 and proc_only * 100 >= len(story) * 44:
            warnings.append(
                f'{clip.name}: 流程注水风险待复核：本条 {end} 秒内有 {proc_only}/{len(story)} 个剧情镜段集中于常规工序/物理位移/程序过场且对白仅 {len(dial)} 句；'
                '请先执行“观众想看吗”门禁——按自然时长核算，清理无信息增量的常规工序与重复覆盖、或与相邻冲突节拍合并，勿硬凑 30 秒或用精致摄影包装无聊流程'
            )
        elif end >= Decimal(26) and len(story) >= 7 and len(dial) <= 2 and dial_secs <= Decimal(5) and turn_segs == 0 and weight_segs <= 1:
            warnings.append(
                f'{clip.name}: 流程注水风险待复核（低密度拖沓结构）：本条长达 {end} 秒（{len(story)} 个剧情镜段、对白累计仅 {dial_secs} 秒），几乎无戏剧转折、威胁升级或沉静情绪重量；'
                '请先执行“观众想看吗”门禁——若属常规过场或时间桥，按自然时长清理冗余停留并核查源稿节拍功能（需改故事时回源授权改版），避免硬凑 30 秒'
            )
        lead_in_secs = Decimal(0)
        for seg in story:
            seg_text = ' '.join(seg['fields'].get('摄影', []) + seg['fields'].get('演出', []))
            if UNIVERSAL_DRAMATIC_TURNS.search(seg_text):
                break
            lead_in_secs += seg['end'] - seg['start']
        if end >= Decimal(24) and dial_secs <= Decimal('2.5') and lead_in_secs >= Decimal('7.5'):
            warnings.append(
                f'{clip.name}: 低密度前摇风险待复核：本条长达 {end} 秒、对白累计仅 {dial_secs} 秒，开场前 {lead_in_secs} 秒均为无核心冲突的抵达/铺垫前摇；'
                '请核查是否可压缩前摇至 3–5 秒并将下一段核心交锋前移，或按自然时长拆为更紧凑的短 Clip'
            )
    return warnings


STATIC_CAMERA = re.compile(r'固定|定镜|(?<!焦点)锁定')
BODY_MOUNT_CAMERA = re.compile(r'绑身|Snorricam|头部锁定', re.I)


def camera_kind(move: str):
    cleaned = NEGATED_MOVE.sub('', move)
    if STATIC_CAMERA.search(cleaned) and not SEQUENTIAL_CAMERA.search(cleaned) and not BODY_MOUNT_CAMERA.search(cleaned):
        return '固定', 0
    for pattern, minimum, name in CAMERA_MOVES:
        if pattern.search(cleaned):
            return name, minimum
    return None, 0


def size_jump(text: str) -> int:
    """Number of shot-size steps a push/pull spans, from '从A…到B' in the camera line."""
    m = re.search(r'从\s*([^\s，。到至]+?)\s*(?:推近|推进|拉远|后拉|拉|推)?\s*(?:到|至)\s*([^\s，。]+)', text)
    if not m:
        return 0
    a, b = size_rank(m.group(1)), size_rank(m.group(2))
    return abs(a - b) if a is not None and b is not None else 0


def has_physical_motion_measure(camera_text: str) -> bool:
    """True when camera motion specifies displacement/speed/angle or shot-size change (excluding lens/height specs)."""
    cleaned = CAMERA_STATIC_SPEC.sub('', camera_text)
    return bool(CAMERA_PHYSICAL_MEASURE.search(cleaned)) or size_jump(camera_text) >= 1


def motion_review_threshold(camera_text: str, base: Decimal = Decimal(3)) -> tuple[Decimal, str | None]:
    """Dynamic long-shot review threshold based on physically quantified primary camera movement.

    Returns (threshold_seconds, move_kind_if_elevated). Mere duration ('用N秒') stays at base.
    """
    kind, _ = camera_kind(camera_text)
    if kind in (None, '固定', '手持', '微推/微拉', '急推/甩镜', '摇镜'):
        return base, None
    if not has_physical_motion_measure(camera_text):
        return base, None
    if kind == '环绕':
        return (Decimal(12) if ORBIT_180.search(camera_text) else Decimal(8)), kind
    if kind in ('升降/揭示', '穿行/FPV'):
        return Decimal(8), kind
    if kind == '推拉':
        return (Decimal(8) if size_jump(camera_text) >= 2 else Decimal(5)), kind
    if kind == '横移/跟拍':
        return Decimal(5), kind
    return base, None


def static_flat_warnings(text: str) -> list[str]:
    """Flag multi-shot clips where >=80% of story shots default to static eye-level framing."""
    warnings = []
    for clip in parse_clips(text):
        scene = next((c for n, _, c in split_blocks(clip.body) if n == '具体情节'), '')
        segs = [s for s in split_segments(scene) if s['full']]
        story = segs[1:] if segs and segs[0]['start'] == 0 and segs[0]['end'] <= Decimal('1.5') else segs
        shots = []
        for seg in story:
            if not shots or re.search(r'切至|切到|切回|硬切|反打|甩镜', seg['size']):
                shots.append([])
            shots[-1].append(seg)
        clip_end = segs[-1]['end'] if segs else Decimal(0)
        if len(shots) < 2 or (len(shots) < 4 and clip_end < Decimal(15)):
            continue
        flat_count = 0
        for shot in shots:
            cam_text = ' '.join(s['move'] for s in shot)
            photo_text = ' '.join(' '.join(s['fields'].get('摄影', [])) for s in shot)
            head_text = ' '.join(s['size'] for s in shot)
            kind, _ = camera_kind(cam_text)
            if kind in (None, '固定') and not NON_FLAT_CAMERA.search(cam_text + ' ' + photo_text + ' ' + head_text):
                flat_count += 1
        if flat_count * 100 >= len(shots) * 80:
            warnings.append(
                f'{clip.name}: 反全固定平视惰性待复核：除首秒定位外有 {flat_count}/{len(shots)} 镜为固定平视；'
                '若为有意克制或静默观察可保留并在块外写明理由，否则复核能否引入高低位压迫、前景遮挡、移焦或大幅主运镜'
            )
    return warnings


MID_CLIP_FREEZE_HOLD = re.compile(
    r'(?:第\s*\d+(?:\.\d+)?\s*秒?\s*[至到-]\s*\d+(?:\.\d+)?\s*秒|末\s*\d+(?:\.\d+)?\s*秒)[^，。；]{0,16}(?:稳停|稳住|彻底固定|固定不动|停稳|停住)'
)
DELAYED_FREEZE_MOVE_RE = re.compile(
    r'前\s*(\d+(?:\.\d+)?)\s*秒[^，。；]{0,12}(?:固定|不动|静止|定镜)'
)
NON_FACE_CLOSEUP_HEAD = re.compile(
    r'手部|双手|掌心|手指|指节|脚部|靴|足|物件|道具|木桨|箱|锁|铁链|铁牌|刀|剑|绳|门|窗|龙爪|巨爪|鳞|翼|尾|根台|局部|插入|地图|纸|信|杯|碗|药|伤处|伤口|伤翼|火盆|灯|水囊|桌面|开关|书页|台灯|钥匙|瓶|签契|压蜡|印戒|蜡封|契约|旧图|笔|墨'
)
FACE_FOCUS_WORDS = re.compile(r'脸|面庞|面部|眼|眸|瞳|眉|唇|嘴|颌|喉|神情|神态|表情|侧脸')
OBJECT_FOCUS_ONLY_RE = re.compile(
    r'焦点(?:死)?锁[^，。；]{0,14}(?:手|指|掌|木桨|铁牌|油布|道具|刀|剑|锁|链|绳|杯|碗|纸|箱|鳞|爪|门|窗|伤)'
)
STEP_JUMP_ANCHOR_RE = re.compile(
    r'极轻一跳|失焦半寸|惯性未垮|滞后半拍|残着半秒|留着半秒|骤然切回|纹丝不动半秒|静止保持'
)
STEP_JUMP_TURN_RE = re.compile(r'下一瞬|下一拍|随即|紧接着|随后')
WEAK_EXPRESSION_DILUTER_RE = re.compile(
    r'微不可察|极其克制|极克制|纹丝不动|冷硬不动|冷稳不动|毫无波动|'
    r'(?:松开|放缓|微松|微收|微扬|微压)半分|'
    r'嘴唇(?:平直|沉稳|干脆|冷硬|一字一顿冷硬)?开合'
)
FACIAL_MUSCLE_ZONES = (
    ('brow_eye', re.compile(
        r'(?:眉(?:心|峰|弓|梢|毛|间|骨)|眼(?:睑|眶|角|珠|睛|眸|神|底)|瞳孔|睫毛)[^，。；]{0,10}'
        r'(?:拧|皱|紧锁|压沉|下压|压低|舒展|舒开|上挑|轻挑|抬|睁大|骤睁|微眯|眯|泛红|蓄|湿亮|水光|泪|颤|绷|扫|审视|垂|低敛|眨|收缩|放大|变硬|发直|游移|柔和|收紧|微收|紧收|松开)'
        r'|抬眼|垂眼|低眼|瞪视|快眨|慢眨|眨眼|\bAU(?:1|2|4|5|7|41|42|43|44|45)\b'
    )),
    ('cheek_jaw_nose', re.compile(
        r'(?:咬肌|腮帮|牙关|下颌|下巴|鼻翼|鼻孔|鼻梁|脸颊|面颊|颧骨)[^，。；]{0,10}'
        r'(?:鼓|搏动|咬紧|收紧|微收|紧收|绷|颤|松弛|松开|下落|抬正|抬起|微抬|顶起|压定|内收|张开|翕|皱|抽紧|泛红|汗|沉)'
        r'|吸气|倒吸|鼻吸|吐气|呼气|喘|屏息|屏住呼吸|呼吸停|\bAU(?:6|9|11|17|26|38|82)\b'
    )),
    ('mouth_lip', re.compile(
        r'(?:嘴唇|双唇|下唇|上唇|唇线|唇角|嘴角)[^，。；]{0,10}'
        r'(?:抿|压紧|咬|颤|松|微张|张开|分开|抽动|下沉|下压|撇|扯|上提|扬|提回|弧度|收平|收紧|紧闭|合紧|发白|内收|干裂)'
        r'|咬破下唇|抿唇|撇嘴|冷笑|\bAU(?:10|12|14|15|16|18|20|23|24|25|27|28)\b'
    )),
    ('throat_posture', re.compile(
        r'(?:喉结|咽喉|喉间)[^，。；]{0,10}(?:滚|动|咽|吞|哽|紧|颤)'
        r'|深咽|吞咽|咽下|咽回|咽沫|呼吸(?:放浅|收紧|变急|急促|变沉|加重|一滞|放缓|沉下)|锁骨[^，。；]{0,8}(?:抬|起伏|绷)|胸口[^，。；]{0,8}(?:起伏|抬|沉|绷)|肩背[^，。；]{0,8}(?:挺直|压稳|垮|塌|松|绷直)|颈动脉'
    )),
)
DELAYED_FREEZE_MIN_SEC = Decimal('2.0')


def facial_expression_profile(expression_text: str) -> tuple[list[str], int]:
    """Return (weak_diluter_hits, active_facial_muscle_zone_count) for face close-ups."""
    weak_hits = list(dict.fromkeys(WEAK_EXPRESSION_DILUTER_RE.findall(expression_text)))
    cleaned = WEAK_EXPRESSION_DILUTER_RE.sub('', expression_text)
    zones = sum(1 for _, pat in FACIAL_MUSCLE_ZONES if pat.search(cleaned))
    return weak_hits, zones


def delayed_freeze_seconds(motion_text: str) -> Decimal | None:
    """Return leading static-hold duration (>=2s) when a shot freezes upfront before moving."""
    m = DELAYED_FREEZE_MOVE_RE.search(motion_text)
    if not m:
        return None
    secs = Decimal(m.group(1))
    if secs < DELAYED_FREEZE_MIN_SEC:
        return None
    cleaned = NEGATED_MOVE.sub('', motion_text)
    has_non_static_move = any(
        name != '固定' and pattern.search(cleaned)
        for pattern, _, name in CAMERA_MOVES
    )
    return secs if has_non_static_move else None


def is_face_closeup_segment(size_text: str, photo_text: str, expression_text: str, people_count: int | None) -> bool:
    """True when a segment frames a human face close-up/tight shot (not a hand/prop/creature insert)."""
    rank = size_rank(size_text)
    if rank is None or rank < CLOSE:
        return False
    if people_count == 0 or '表情不适用' in expression_text:
        return False
    if NON_FACE_CLOSEUP_HEAD.search(size_text):
        return False
    if OBJECT_FOCUS_ONLY_RE.search(photo_text) and not FACE_FOCUS_WORDS.search(size_text + ' ' + photo_text):
        return False
    return True


ADDRESSEE_LOCK_RE = re.compile(
    r'(?:向|对|朝|冲|直视|俯盯|迎视|盯住|锁死|看着|转向|面对|望向|画外)[^，。；:：]{1,16}'
)
OFFSCREEN_MENTION_RE = re.compile(r'[^\s，。；、]{1,8}不在(?:画面|画|镜头)内')


def addressee_ambiguity_warnings(text: str) -> list[str]:
    """Flag multi-party dialogue where model human-to-human prior risks wrong addressee."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        cast = cast_names(blocks.get('角色', ''))
        if len(cast) < 2:
            continue
        mapped = mapped_names(blocks.get('参考资产', ''))
        non_human_tokens: list[tuple[str, str]] = []
        for name in mapped:
            if name in cast:
                continue
            for en in re.findall(r'[A-Za-z]{3,}', name):
                non_human_tokens.append((en, name))
            if not re.search(r'[A-Za-z]', name) and len(name) >= 2:
                non_human_tokens.append((name, name))
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        lines = [d for d in audio_lines(blocks.get('声音', '')) if not HM.match(d['text'])]
        for line in lines:
            label = f"{clip.name} {line['start']}s-{line['end']}s"
            overlap = [s for s in segs if s['start'] < line['end'] and s['end'] > line['start']]
            if not overlap:
                continue
            seg_text = ' '.join(
                ' '.join(s['fields'].get('摄影', []) + s['fields'].get('演出', []) + s['fields'].get('互动', []))
                for s in overlap
            )
            seg_in_frame = OFFSCREEN_MENTION_RE.sub('', seg_text)
            speaker = next((c for c in cast if line['speaker'].startswith(c)), None)
            framed_humans = [h for h in cast if h in seg_in_frame]
            other_humans = [h for h in framed_humans if h != speaker]
            vocative_hit = None
            for tok, full_name in non_human_tokens:
                if re.search(r'[A-Za-z]', tok):
                    if re.search(rf'\b{re.escape(tok)}\b', line['text']) and (tok in seg_in_frame or full_name in seg_in_frame):
                        vocative_hit = tok
                        break
                elif tok in line['text'] and tok in seg_in_frame:
                    vocative_hit = tok
                    break
            if vocative_hit and other_humans:
                warnings.append(
                    f'{label}: 说话对象错位风险：台词点名“{vocative_hit}”，但同镜画框内同时存在另一人类“{other_humans[0]}”；'
                    f'视频模型具强“人对人对话先验”，易误演成对人类说话——首选切出仅含说话人与“{vocative_hit}”的双主体近景将无关人类移出画框，'
                    f'或确保镜头与[声音]行显式背向人类并直视“{vocative_hit}”开口'
                )
            elif len(framed_humans) >= 3 and not ADDRESSEE_LOCK_RE.search(line['speaker']):
                warnings.append(
                    f'{label}: 多人同框说话对象未锁定：本镜同时出现 {len(framed_humans)} 名角色，但 [声音] 对白行未明确写清向谁开口；'
                    '请在演出与 [声音] 冒号前显式点明面向与听话对象，防模型对错人说话'
                )
    return warnings


def craft_warnings(text: str) -> list[str]:
    """Camera/composition and close-up cues; interaction/density need semantic review."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        scene = blocks.get('具体情节', '')
        people = re.search(r'只有\s*(\d+)\s*人', blocks.get('角色', ''))
        dial = [d for d in audio_lines(blocks.get('声音', '')) if not HM.match(d['text'])]
        camera_seen: dict[str, int] = {}
        sound_seen: dict[str, int] = {}
        segs = [s for s in split_segments(scene) if s['full']]
        for seg in segs:
            label = f"{clip.name} {seg['start']}s-{seg['end']}s"
            length = seg['end'] - seg['start']
            photo_line = ' '.join(seg['fields'].get('摄影', []))
            move_line = ' '.join(seg['fields'].get('运镜', []))
            motion_text = move_line or photo_line
            camera_all = (photo_line + ' ' + move_line).strip()
            sound_line = ' '.join(seg['fields'].get('声音', []))
            if BOILERPLATE_CRAFT.search(camera_all) or BOILERPLATE_CRAFT.search(sound_line):
                warnings.append(f'{label}: 摄影/声音含泛化占位套话；写清本镜独有的构图关系、焦点对象与具体声源')
            if len(photo_line.strip()) >= 24:
                camera_seen[photo_line.strip()] = camera_seen.get(photo_line.strip(), 0) + 1
            if len(sound_line.strip()) >= 12:
                sound_seen[sound_line.strip()] = sound_seen.get(sound_line.strip(), 0) + 1
            kind, minimum = camera_kind(motion_text)
            moving = kind not in (None, '固定')
            if moving and seg is not segs[-1] and not any(d['start'] < seg['end'] and d['end'] > seg['start'] for d in dial):
                freeze_hit = MID_CLIP_FREEZE_HOLD.search(motion_text)
                if freeze_hit:
                    warnings.append(
                        f'{label}: 片内中段动态镜后段提前稳停（“{freeze_hit.group(0)}”）：末秒静止仅适用于 Clip 尾镜，'
                        '无对白动作/遭遇镜末尾写稳停易让模型提前僵帧发呆；请让运镜延续至切点顺势动作匹配切'
                    )
            if moving and kind not in ('手持', '急推/甩镜', '摇镜') and not has_physical_motion_measure(motion_text):
                warnings.append(
                    f'{label}: 运镜“{seg["move"]}”未写距离、速度、角度或起止景别变化'
                    '（仅写“用N秒”不算物理量化；写成“以 30 km/h 跟拍约 14 米”或“用 4 秒从中景推至近景”）'
                )
            if RACK_FOCUS_RE.search(camera_all) and not RACK_FOCUS_TRIGGER.search(camera_all):
                warnings.append(
                    f'{label}: 移焦/转焦未写触发动作或时间窗口；写明何时起焦、用几秒移向目标（如“第7.5秒随她挪近用1秒移焦至粗杆”）'
                )
            jump = size_jump(motion_text)
            if kind == '推拉' and jump >= 2:
                minimum = max(minimum, Decimal(6))
            if moving and length < minimum:
                warnings.append(f'{label}: {kind}运镜只给了 {length} 秒，建议至少 {minimum} 秒（运镜幅度越大，时长越长）')
            freeze_lead = delayed_freeze_seconds(motion_text)
            if freeze_lead is not None:
                warnings.append(
                    f'{label}: 起段冻结延迟运镜风险（前 {freeze_lead:g} 秒固定后再动）：'
                    'AI 视频模型易将前段完全僵死、后段突兀跳变；请改为从起帧匀速启动运镜，或拆成独立两镜'
                )
            for a, b in CAMERA_CONFLICTS:
                if a in motion_text and b in motion_text:
                    if a == '固定' and SEQUENTIAL_CAMERA.search(motion_text) and freeze_lead is None:
                        continue
                    warnings.append(f'{label}: 同一段同时有“{a}”和“{b}”；一镜一个主运动（先后过渡请写明“先…再…”或“最后…停住”）')
            rank = size_rank(seg['size'])
            expression = ' '.join(seg['fields'].get('演出', []))
            people_n = int(people.group(1)) if people else None
            cues = len(set(EXPRESSION_CUES.findall(expression)))
            if is_face_closeup_segment(seg['size'], photo_line, expression, people_n):
                if cues < 2 and '不适用' not in expression:
                    warnings.append(f'{label}: {seg["size"]}的表情只有 {cues} 个可见线索；近景/特写写 2–4 个（眼、眉、嘴、呼吸、手）')
                if STEP_JUMP_ANCHOR_RE.search(expression) and STEP_JUMP_TURN_RE.search(expression):
                    warnings.append(
                        f'{label}: 单镜多阶表情硬跳风险：人脸近景/特写内混写了前段滞留/亚像素微跳与多拍反转；'
                        'Seedance 易演成前僵后跳割裂，建议拆为跨镜接力或改写为单向连续渐变（有意风格化可保留）'
                    )
                weak_hits, muscle_zones = facial_expression_profile(expression)
                zero_amp_hit = any(tok in expression for tok in ('微不可察', '松开半分', '放缓半分', '微松半分'))
                if weak_hits and (muscle_zones < 2 or zero_amp_hit):
                    warnings.append(
                        f'{label}: 特写弱表情稀释风险（“{"、".join(weak_hits[:3])}”）：AI 对面部指令存在振幅衰减，'
                        '此类虚弱词易演成呆滞假脸；若非有意拍冷面定格/昏迷，请改写为 1–2 个镜头清晰可读的眼神、呼吸或表情支点（不堆肌肉配额）'
                    )
            if len(set(LAYOUT_WORDS.findall(camera_all))) < 2:
                warnings.append(f'{label}: 画面只有 {len(set(LAYOUT_WORDS.findall(camera_all)))} 个方位词；写清前景/中景/背景与画面左/右/上/下各有什么')
        for field_name, seen in (('摄影', camera_seen), ('声音', sound_seen)):
            if any(count >= 3 for count in seen.values()):
                warnings.append(f'{clip.name}: 多个镜段逐字复用相同{field_name}套话（≥3段）；按每镜具体画面与声源重写，避免模板化退化')
        visual_text = blocks.get('场景', '') + '\n' + scene
        visual_text = visual_text.replace('场景只含参考所示内容，不增加家具或房间', '')
        neg_hits = NEGATIVE_BAN_RE.findall(visual_text)
        if len(neg_hits) >= 6:
            warnings.append(f'{clip.name}: [场景]/[具体情节] 含 {len(neg_hits)} 处否定视觉禁令；过多否定易触发模型误画并稀释动作权重，优先改写为简洁的正向可见状态（必要硬防错留在 [保持一致]）')
    return warnings


KINSHIP_PRONOUN_RE = re.compile(
    r'(?:长女|次女|幼女|幼弟|长子|次子|长姐|孙儿|孙女|女儿|儿子|姐姐|妹妹|哥哥|弟弟|母亲|父亲|祖母|祖父)'
)

BAR_NOUN_PAT = r'(?:暗铁竖栅|粗铁竖栅|黑铁竖栅|冷铁竖栅|铁栅|竖栅|铁栏|笼栅|栅隙|栅栏|栏杆|铁条)'
LARGE_PART_PAT = r'(?:龙首|龙头|龙颅|龙颈|龙吻|龙鼻|粉鼻|鼻端|鼻尖|张吻|双角|龙角|兽首|巨首|巨颅|整头|头颅)'
CROSS_BAR_VERB_PAT = r'(?:挤穿|挤出|伸出|探出|钻出|穿过)'
SAFE_CROSS_SUBJ_RE = re.compile(r'(?:手|掌|指|臂|腕|目光|眼神|视线|竖瞳|火星|炭渣|火焰|烟|雪|风|雾|光|撬棍|绳|链)')
BAR_PENETRATION_FWD_RE = re.compile(
    rf'{LARGE_PART_PAT}[^，。；\n]{{0,18}}{CROSS_BAR_VERB_PAT}[^，。；\n]{{0,12}}{BAR_NOUN_PAT}'
)
BAR_PENETRATION_REV_RE = re.compile(
    rf'{CROSS_BAR_VERB_PAT}[^，。；\n]{{0,14}}{BAR_NOUN_PAT}[^，。；\n]{{0,24}}的[^，。；\n]{{0,10}}{LARGE_PART_PAT}'
)
BAR_NEG_TRIGGER_RE = re.compile(
    r'(?:不容|绝不容|不可|不能)[^，。；\n]{0,8}(?:整头|龙头|龙首|巨龙|头颅)[^，。；\n]{0,6}(?:探出|伸出|钻出|挤出)'
)
BAR_NOUN_RE = re.compile(BAR_NOUN_PAT)
BEAST_HEAD_RE = re.compile(r'(?:龙首|龙头|龙眼|龙吻|龙鼻|粉鼻|巨龙|火龙|兽首|巨兽|双角|龙角)')
CAGED_CTX_RE = re.compile(r'(?:笼内|深笼|铁笼|囚笼|栅后|抵栅|抵住[^，。；\n]{0,4}栅|贴栅|扑栏)')
INSIDE_OR_SINGLE_BAR_RE = re.compile(
    r'摄影机置入(?:铁笼|囚笼|深笼)?内部|笼内机位|置身(?:铁笼|囚笼|深笼)内'
    r'|紧贴单(?:根|条)(?:竖栅|铁栅|铁栏|栅缝)|单根(?:粗黑|冷黑|暗铁|冷铁)?(?:竖栅|铁栅|铁栏)'
)
ZORDER_OCCLUSION_RE = re.compile(
    r'(?:自画框(?:最)?上沿|自上沿|自顶梁)[^，。；\n]{0,16}(?:贯穿|直贯|垂贯)[^，。；\n]{0,12}(?:下沿|底梁)'
    r'|(?:垂直|连续|完整|毫无间断地?)遮挡在[^，。；\n]{0,18}(?:前方|外侧|前侧)'
    r'|(?:压过|横压|挡在)[^，。；\n]{0,16}(?:龙首|龙颊|龙角|龙头|双角|面庞|兽首)[^，。；\n]{0,8}(?:前侧|前方|外侧)'
    r'|(?:整颗龙首|龙首与双角|整头|头颅与双角|龙首与龙角)[^，。；\n]{0,12}留在[^，。；\n]{0,12}(?:铁栅|竖栅|铁栏|笼栅)内侧'
)


def rigid_occlusion_warnings(text: str) -> list[str]:
    """Flag narrow-bar rigid-body clipping risks (e.g. dragon head/horns protruding through cage bars)."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        prose = DIALOGUE.sub('', '\n'.join(blocks.get(k, '') for k in ('参考资产', '场景', '生成目标', '具体情节', '保持一致')))
        pen_hits = []
        for m in BAR_PENETRATION_FWD_RE.finditer(prose):
            snippet = m.group(0)
            # Exclude safe subjects (smoke/sparks/hand/gaze) emerging between body part and crossing verb.
            verb_m = re.search(CROSS_BAR_VERB_PAT, snippet)
            if verb_m and SAFE_CROSS_SUBJ_RE.search(snippet[:verb_m.start()]):
                continue
            if snippet not in pen_hits:
                pen_hits.append(snippet)
        for m in BAR_PENETRATION_REV_RE.finditer(prose):
            lead = prose[max(0, m.start() - 14):m.start()]
            if SAFE_CROSS_SUBJ_RE.search(lead):
                continue
            snippet = m.group(0)
            if snippet not in pen_hits:
                pen_hits.append(snippet)
        if pen_hits:
            warnings.append(
                f'{clip.name}: 刚体栅栏穿模风险（大头/巨兽穿越窄栅：“{"、".join(pen_hits[:2])}”）：'
                'AI 扩散模型无 3D 刚体碰撞引擎，写大头/鼻端挤穿或穿过窄铁栅极易把整颗龙首与双角穿模浮到栏杆前方；'
                '请改为“整颗龙首与双角完整留在铁栅内侧后方、仅吻端贴压铁条内侧面”，仅允许小体量人手伸入铁栅内侧'
            )
        neg_hit = BAR_NEG_TRIGGER_RE.search(prose)
        if neg_hit:
            warnings.append(
                f'{clip.name}: 刚体栅栏否定触发风险（“{neg_hit.group(0)}”）：'
                '否定句“不容整头探出”易反向激活模型把整颗头画到栅外；请改为正向结构状态“整颗龙首与双角完整留在铁栅内侧后方”'
            )
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        for seg in segs:
            if seg['start'] == 0 and seg['end'] <= Decimal('1.5'):
                continue
            rank = size_rank(seg['size'])
            if rank is None or rank < 3:
                continue
            seg_text = seg['head'] + '\n' + seg['raw']
            if BAR_NOUN_RE.search(seg_text) and BEAST_HEAD_RE.search(seg_text) and CAGED_CTX_RE.search(seg_text):
                if not INSIDE_OR_SINGLE_BAR_RE.search(seg_text) and not ZORDER_OCCLUSION_RE.search(seg_text):
                    label = f"{clip.name} {seg['start']}s-{seg['end']}s"
                    warnings.append(
                        f'{label}: 隔栅拍笼内巨兽缺前层刚体遮挡层序声明（Z-Order）：'
                        '正面隔密排铁栅拍龙首易触发完整面孔优先导致宽龙头/双角穿模到铁条前方；'
                        '请显式声明“最前景暗铁竖栅自画框上沿笔直贯穿至下沿、连续垂直遮挡在龙首与双角正前方（整头留在铁栅内侧后方）”，'
                        '或将机位置入铁笼内部/紧贴单条栅缝斜拍'
                    )
    return warnings


def kinship_pronoun_warnings(text: str) -> list[str]:
    """Flag kinship/ranking pronouns replacing fixed registered character names."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        registered = set(cast_names(blocks.get('角色', ''))) | set(mapped_names(blocks.get('参考资产', '')))
        if not registered:
            continue
        prose = DIALOGUE.sub('', '\n'.join(blocks.get(k, '') for k in ('生成目标', '具体情节', '保持一致')))
        hits = []
        for m in KINSHIP_PRONOUN_RE.finditer(prose):
            term = m.group(0)
            if any(term in name for name in registered):
                continue
            if term not in hits:
                hits.append(term)
        if hits:
            warnings.append(
                f'{clip.name}: 称谓不统一风险（出现亲属/排行代称：“{"、".join(hits[:4])}”）：'
                '已命名角色请全程统一使用固定名称，避免用亲属或排行代称替换造成视频模型串角'
            )
    return warnings


CARRIER_SHIP_CTX_RE = re.compile(r'囚舰|战船|大船|货船|舰上|船上|中甲板|甲板货井|船舱|船尾')
CARRIER_SHORE_CTX_RE = re.compile(r'卸料岸|石岸|码头|岸边|岸上|泊位|黑水|海水')
CARRIER_PAYLOAD_ASSET_RE = re.compile(r'笼|囚笼|铁笼')
CARRIER_SHIP_ASSET_RE = re.compile(r'(?:囚舰|战舰|战船|货船|大船|木船|帆船|火船|船只|船体|舰|舟|艇)(?:$|[^\u4e00-\u9fff])')
CARRIER_PROP_FALSE_SHIP_RE = re.compile(r'斧|销|锚|缆|绳|牌|桨|刀|矛|剑|钉|钩')

EXTREME_CRISIS_CTX_RE = re.compile(r'火海|火笼|着火[^，。；]{0,6}笼|熊熊燃烧|烈焰|惨叫|凄厉|绝望|死拽|嘶喊|撕裂')
CRISIS_FREEZE_FACE_RE = re.compile(
    r'双唇(?:紧|死)抿[^，。；]{0,8}(?:全程静默|不发一声|静默)|全程静默|僵立不动|僵立在[^，。；]{0,8}一步未退'
)

AIMING_SEG_RE = re.compile(r'端弩|举弩|托紧[^，。；]{0,12}弩|瞄准|平瞄|俯瞄|瞄向|套死|绞盘弩[^，。；]{0,16}上弦|上弦瞄')
RELEASE_EVENT_RE = re.compile(r'扣动|扣机|射出|离槽|离弦|击中|命中|撕裂|贯入|扎入|扎进|砸爆|发射|开火|放箭')

TAIL_HIGH_SPEED_RE = re.compile(r'狂奔|猛扑|扑向|冲向|冲过|冲锋|疾奔|飞奔|同步[^，。；]{0,8}跟移|拼命扑')
TAIL_SETTLE_SPAN_RE = re.compile(
    r'第?\s*(\d+(?:\.\d+)?)\s*(?:s|秒)?\s*[至到-]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)[^，。；]{0,16}(?:收稳|稳住|停稳|停住|静止|不动)'
)
TAIL_LAST_SETTLE_RE = re.compile(
    r'(?:最后|末)\s*(\d+(?:\.\d+)?)\s*(?:s|秒)[^，。；]{0,12}(?:收稳|稳住|停稳|停住|静止|不动)'
)


def spatial_carrier_warnings(text: str) -> list[str]:
    """Flag cross-medium clips (e.g. cage on a ship near shore) that drop the host carrier asset from [参考资产]."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        refs = mapped_names(blocks.get('参考资产', ''))
        if not refs:
            continue
        has_payload = any(CARRIER_PAYLOAD_ASSET_RE.search(r) for r in refs)
        has_ship_ref = any(
            CARRIER_SHIP_ASSET_RE.search(r) and not CARRIER_PROP_FALSE_SHIP_RE.search(r)
            for r in refs
        )
        full_prose = '\n'.join(blocks.get(k, '') for k in ('参考资产', '场景', '具体情节'))
        if has_payload and not has_ship_ref and CARRIER_SHIP_CTX_RE.search(full_prose) and CARRIER_SHORE_CTX_RE.search(full_prose):
            warnings.append(
                f'{clip.name}: 物理宿主载体脱落风险：[参考资产] 绑定了囚笼等被载物，正文同时涉及船/舰甲板与岸边/泊位跨介质关系，'
                '但 [参考资产] 未绑定船/舰载体资产；多图模型极易把船上的笼子直接放到岸上导致空间逻辑崩塌——参考超限时宁可降级小道具，不可删掉宿主载体'
            )
    return warnings


def crisis_freeze_warnings(text: str) -> list[str]:
    """Flag extreme life-or-death crisis clips where a protagonist close-up is frozen by closed-lip stillness."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        scene_all = blocks.get('生成目标', '') + '\n' + blocks.get('具体情节', '')
        crisis_hits = set(EXTREME_CRISIS_CTX_RE.findall(scene_all))
        if len(crisis_hits) < 2:
            continue
        people = re.search(r'只有\s*(\d+)\s*人', blocks.get('角色', ''))
        people_n = int(people.group(1)) if people else None
        for seg in split_segments(blocks.get('具体情节', '')):
            if not seg['full']:
                continue
            photo_line = ' '.join(seg['fields'].get('摄影', []))
            expr_line = ' '.join(seg['fields'].get('演出', []))
            if not is_face_closeup_segment(seg['size'], photo_line, expr_line, people_n):
                continue
            hit = CRISIS_FREEZE_FACE_RE.search(photo_line + ' ' + expr_line)
            if hit:
                warnings.append(
                    f"{clip.name} {seg['start']}s-{seg['end']}s: 高烈度生死危机反木头人预警（“{hit.group(0)}”）："
                    '角色正面临火烧/绝境/拉扯等极端危机，严禁机械套用 L-Cut 闭唇僵立模板导致演成面瘫发呆；'
                    '请改为肉眼剧烈可读的崩泪挣扎/生理痛颤，或回源授权补入极短本能呼喊'
                )
    return warnings


def aiming_stall_warnings(text: str) -> list[str]:
    """Flag clips with prolonged or repeated aiming shots without any weapon release/firing payoff."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        story = segs[1:] if segs and segs[0]['start'] == 0 and segs[0]['end'] <= Decimal('1.5') else segs
        if not story:
            continue
        full_action = '\n'.join(
            ' '.join(s['fields'].get('摄影', []) + s['fields'].get('演出', []))
            for s in story
        )
        if RELEASE_EVENT_RE.search(full_action):
            continue
        aim_segs = []
        for s in story:
            seg_text = ' '.join(s['fields'].get('摄影', []) + s['fields'].get('演出', []))
            if AIMING_SEG_RE.search(seg_text):
                aim_segs.append((s['start'], s['end'], s['end'] - s['start']))
        long_aims = [a for a in aim_segs if a[2] >= Decimal('3.5')]
        if len(aim_segs) >= 2 or long_aims:
            total_aim = sum((a[2] for a in aim_segs), Decimal(0))
            warnings.append(
                f'{clip.name}: 杀机时钟预警（瞄准而不发空转）：本条有 {len(aim_segs)} 段纯瞄准/上弦镜（累计 {total_aim} 秒）且整条未扣机发射；'
                '既拖沓节奏又违背战术常识——请压缩干瞄、后置到目标暴露瞬间再举械锁靶，或将释放结果并入同条'
            )
    return warnings


def tail_braking_warnings(text: str) -> list[str]:
    """Flag tail shots that pack high-speed running/lunging with <1.0s settle time (causes mid-action tail frames)."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        if not segs:
            continue
        last = segs[-1]
        length = last['end'] - last['start']
        tail_body = ' '.join(
            last['fields'].get('摄影', []) + last['fields'].get('运镜', []) + last['fields'].get('演出', [])
        )
        speed_hit = TAIL_HIGH_SPEED_RE.search(tail_body)
        if not speed_hit:
            continue
        settle_secs = None
        m_span = TAIL_SETTLE_SPAN_RE.search(tail_body)
        if m_span:
            settle_secs = Decimal(m_span.group(2)) - Decimal(m_span.group(1))
        else:
            m_last = TAIL_LAST_SETTLE_RE.search(tail_body)
            if m_last:
                settle_secs = Decimal(m_last.group(1))
        if (settle_secs is not None and settle_secs < Decimal('1.0')) or (length < Decimal('4.0') and (settle_secs is None or settle_secs < Decimal('1.2'))):
            detail = f'仅留 {settle_secs} 秒收稳' if settle_secs is not None else '未留足 ≥1.2 秒落地稳姿'
            warnings.append(
                f"{clip.name} {last['start']}s-{last['end']}s: 尾镜高速位移刹停不足风险（“{speed_hit.group(0)}”，段长 {length} 秒且{detail}）："
                'Seedance 极易在尾帧停在奔跑/扑冲进行中的动态模糊帧，导致无法衔接下条 Clip；'
                '请将位移前移并拆出独立 2–3 秒静态到位/锁靶尾镜，或留足 ≥1.2 秒明确落地停稳姿态'
            )
    return warnings


COAXIAL_CAMERA_RE = re.compile(r'同轴(?:特写|近景|镜头)|正面同轴')
EXPLICIT_GAZE_DIR_RE = re.compile(
    r'(?:望向|盯向|盯紧|紧盯|看向|仰望|俯望|俯盯|追望|追锁|直视|直锁|死锁|垂俯|斜望|朝向|面朝|转向|迎向|目光[^，。；]{0,12}(?:落|移|盯|望|看|指|转|锁)|视线[^，。；]{0,12}(?:落|移|盯|望|看|指|转|锁))[^，。；]{0,16}(?:左|右|上|下|前|后|镜头外)'
)
BG_FIRE_RE = re.compile(r'背景[^，。；]{0,18}(?:火海|火笼|着火|燃烧囚舰)')
GAZE_TO_FIRE_RE = re.compile(r'(?:迎着|望向|盯向|看向|仰望|朝向)[^，。；]{0,14}(?:火海|火笼|火船|燃烧囚舰)')
OFFSCREEN_VOICE_RE = re.compile(r'画外|旁白|独白')


def single_shot_gaze_geometry_warnings(text: str) -> list[str]:
    """Flag single-speaker close-ups that use coaxial framing, lack explicit gaze direction in 摄影：, or put the spoken-to fire/target behind the speaker."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        cast = cast_names(blocks.get('角色', ''))
        if not cast:
            continue
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        lines = [d for d in audio_lines(blocks.get('声音', '')) if not HM.match(d['text'])]
        for seg in segs:
            rank = size_rank(seg['size'])
            if rank is None or rank < CLOSE:
                continue
            photo = ' '.join(seg['fields'].get('摄影', []))
            act = ' '.join(seg['fields'].get('演出', []))
            # Only check segments where an on-camera speaker is talking
            active_lines = [
                d for d in lines
                if d['start'] < seg['end'] and d['end'] > seg['start']
                and not OFFSCREEN_VOICE_RE.search(d['speaker'])
            ]
            if not active_lines:
                continue
            framed_people = [h for h in cast if h in OFFSCREEN_MENTION_RE.sub('', photo)]
            if len(framed_people) > 1:
                continue
            label = f"{clip.name} {seg['start']}s-{seg['end']}s"
            if COAXIAL_CAMERA_RE.search(photo):
                warnings.append(
                    f'{label}: 单人说话特写同轴盯镜风险（“{COAXIAL_CAMERA_RE.search(photo).group(0)}”）：'
                    '单人向画外对象说话写“同轴特写”易让模型直视镜头；请改为偏轴略仰/略俯，并在 摄影： 明确面朝方向与画面左/右略高/略低镜头外视线落点'
                )
            elif not EXPLICIT_GAZE_DIR_RE.search(photo) and not EXPLICIT_GAZE_DIR_RE.search(act):
                warnings.append(
                    f'{label}: 单人说话近景/特写未写清视线落点方向：请在 摄影： 正面写明说话人面朝方向与视线落在画面左/右及偏高/偏低镜头外，防模型盯镜头或朝空处自言自语'
                )
            if BG_FIRE_RE.search(photo) and GAZE_TO_FIRE_RE.search(photo + ' ' + act):
                warnings.append(
                    f'{label}: 说话方向与背景火海倒置风险：演出朝向火海/火笼说话，但 摄影： 却将火海/火笼写在说话人“背景”中；'
                    '这会导致模型将人物画成背对火海自言自语——应让火海位于镜头外前景侧打亮人脸，背景写反侧暗影/地标'
                )
    return warnings


def vocative_response_closure_warnings(text: str) -> list[str]:
    """Flag dialogue that explicitly calls a registered character/creature by name without showing their post-utterance reaction."""
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        cast = cast_names(blocks.get('角色', ''))
        mapped = mapped_names(blocks.get('参考资产', ''))
        targets: list[tuple[str, str]] = []
        seen_toks: set[str] = set()
        for full_name in list(dict.fromkeys(cast + mapped)):
            en_toks = re.findall(r'[A-Za-z]{3,}', full_name)
            if en_toks:
                for tok in en_toks:
                    if tok not in seen_toks:
                        seen_toks.add(tok)
                        targets.append((tok, full_name))
        if not targets:
            continue
        segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
        lines = [d for d in audio_lines(blocks.get('声音', '')) if not HM.match(d['text'])]
        for line in lines:
            speaker_name = next((c for c in cast if line['speaker'].startswith(c)), None)
            called = []
            for tok, full_name in targets:
                if speaker_name and (tok in speaker_name or full_name == speaker_name):
                    continue
                if re.search(rf'\b{re.escape(tok)}\b', line['text']):
                    called.append((tok, full_name))
            if not called:
                continue
            # Check if the called target is visible during or AFTER the utterance starts
            for tok, full_name in called:
                overlap_segs = [s for s in segs if s['start'] < line['end'] and s['end'] > line['start']]
                after_segs = [s for s in segs if s['start'] >= line['start']]
                # In-frame during speech (not merely as offscreen mention)
                in_frame_during = any(
                    (tok in OFFSCREEN_MENTION_RE.sub('', ' '.join(s['fields'].get('摄影', [])))
                     or full_name in OFFSCREEN_MENTION_RE.sub('', ' '.join(s['fields'].get('摄影', []))))
                    for s in overlap_segs
                )
                # Cut to target's reaction after speech starts (strictly after the speaking segment starts)
                speaking_starts = {s['start'] for s in overlap_segs}
                later_reaction = any(
                    s['start'] not in speaking_starts
                    and (tok in OFFSCREEN_MENTION_RE.sub('', ' '.join(s['fields'].get('摄影', [])))
                         or full_name in OFFSCREEN_MENTION_RE.sub('', ' '.join(s['fields'].get('摄影', []))))
                    for s in after_segs
                )
                if not in_frame_during and not later_reaction:
                    warnings.append(
                        f"{clip.name} {line['start']}s-{line['end']}s: 点名呼唤缺少听后反应闭环（台词点名“{tok}”，但开口时及说完后至本条结束均未切出 {tok} 的听后反应镜）："
                        f'请于台词尾半句 L-Cut 或落音紧接下一镜切出 {tok} 清晰可读的动态听后回应，避免情感核心句沦为单向自言自语'
                    )
    return warnings


# Clip boundary isolation (narrative-planning.md § Clip 边界隔离). WARN only.
def boundary_warnings(text: str) -> list[str]:
    warnings = []
    rows = [(c, beat_texts(c)) for c in parse_clips(text)]
    for clip, beats in rows:
        if not beats:
            continue
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        people_m = PEOPLE.search(blocks.get('角色', ''))
        is_zero_people = bool(people_m and int(people_m.group(1)) == 0)
        slate_exempt = bool(SLATE_EXEMPT_RE.search(clip.metadata)) or is_zero_people
        (fsize, fmove, first), (lsize, lmove, last) = beats[0], beats[-1]
        move_tail_line = ' '.join(l for l in last.splitlines() if l.strip().startswith('运镜'))
        camera_line = move_tail_line or ' '.join(l for l in last.splitlines() if l.strip().startswith('摄影'))
        end_line = last.split('→', 1)[-1]
        camera_tail = re.split(r'[，。；]', camera_line.rstrip('。'))[-1] if camera_line else ''
        tail = ' '.join([lmove if not camera_line else '', camera_tail, end_line])
        moving = MOVING_TAIL.search(tail)
        if moving and not STILL_TAIL.search(camera_tail + ' ' + end_line):
            warnings.append(f'{clip.name}: 尾镜可能仍在运动（“{moving.group(0)}”）；末0.5–1秒镜头应稳住并保留活态呼吸/目光压力')
        if not slate_exempt:
            if not STATIC_CAMERA.search(fmove):
                warnings.append(f'{clip.name}: 首镜运镜为 “{fmove}”；定位秒应为固定')
            segs = [s for s in split_segments(blocks.get('具体情节', '')) if s['full']]
            if segs and segs[0]['end'] - segs[0]['start'] > Decimal('1.5'):
                warnings.append(f"{clip.name}: 首段 {segs[0]['end'] - segs[0]['start']} 秒；定位秒约 1 秒，人物到位、不说台词、不做动作")
            rank = size_rank(fsize)
            if rank is not None and rank > 3:
                warnings.append(f'{clip.name}: 首镜是{fsize}；定位秒默认全景，按戏份可用中景')
            picture = ' '.join(l for l in first.splitlines() if l.strip().startswith('摄影'))
            if not STATE_WORDS.search(picture or first[:160]):
                warnings.append(f'{clip.name}: 首镜画面未写人物位置/朝向/持物；定位秒需让画面先到位')
    for (prev, pb), (nxt, nb) in zip(rows, rows[1:]):
        if not pb or not nb:
            continue
        a = size_rank(pb[-1][0])
        nxt_segs = [s for s in split_segments(next((c for n, _, c in split_blocks(nxt.body) if n == '具体情节'), '')) if s['full']]
        has_slate = bool(nxt_segs and len(nb) >= 2 and nxt_segs[0]['start'] == 0 and nxt_segs[0]['end'] <= Decimal('1.5'))
        candidates = (nb[0], nb[1]) if has_slate else (nb[0],)
        distinct = False
        for cand in candidates:
            b = size_rank(cand[0])
            if (a is not None and b is not None and abs(a - b) >= 2) or ANGLE_CHANGE.search(cand[0] + cand[2][:60]):
                distinct = True
                break
        if a is not None and size_rank(nb[0][0]) is not None and not distinct:
            shown = nb[1][0] if has_slate else nb[0][0]
            warnings.append(f'{prev.name}→{nxt.name}: 尾镜{pb[-1][0]}与首镜{shown}相近且未写换角度/换对象；边界应明显换镜头')
    return (warnings + craft_warnings(text) + literal_activation_warnings(text) + optical_scale_anchor_warnings(text)
            + rigid_occlusion_warnings(text)
            + spatial_carrier_warnings(text) + crisis_freeze_warnings(text)
            + aiming_stall_warnings(text) + tail_braking_warnings(text)
            + single_shot_gaze_geometry_warnings(text) + vocative_response_closure_warnings(text)
            + gore_youtube_safety_warnings(text)
            + variety_warnings(text) + static_flat_warnings(text)
            + risk_warnings(text) + asset_restatement_warnings(text) + offscreen_gaze_warnings(text)
            + addressee_ambiguity_warnings(text) + procedural_filler_warnings(text)
            + kinship_pronoun_warnings(text))



GORE_YOUTUBE_RE = re.compile(
    r'撕裂[^，。；\n]{0,8}皮肉|皮开肉绽|血肉模糊|绽开血花|血花|溅血|温血[^，。；\n]{0,4}溅'
    r'|鲜血狂涌|鲜血淋漓|鲜血浸透|鲜血[^，。；\n]{0,6}滴落|狂涌鲜血|涌血|浴血|血泥|血污'
    r'|滴血|淌血|带血箭|血袖|血口|喷血|断肢|碎肉|内脏|开膛'
)
GORE_EXEMPT_RE = re.compile(r'R级血腥豁免\s*[:：]\s*([^\n。；]+)', re.I)


def gore_youtube_safety_warnings(text: str) -> list[str]:
    """Warn on graphic blood/gore imagery that risks YouTube yellow-icon demonetization or AI filter blocks."""
    warnings = []
    for clip in parse_clips(text):
        if GORE_EXEMPT_RE.search(clip.metadata):
            continue
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        scan_text = '\n'.join(
            blocks.get(k, '') for k in ('参考资产', '场景', '生成目标', '具体情节', '视觉风格', '声音', '保持一致')
        )
        hits = []
        for m in GORE_YOUTUBE_RE.finditer(scan_text):
            tok = m.group(0)
            if tok not in hits:
                hits.append(tok)
        if hits:
            warnings.append(
                f'{clip.name}: 血腥/YouTube黄标风险（检出“{"、".join(hits[:5])}”）：'
                '默认须守 PG-13 绿标克制受创底线——严禁写开放性皮肉撕裂、鲜血喷溅/狂涌/滴落、血花、血泥、血污、浴血或带血箭杆；'
                '请改用衣物划破撕口、深暗湿渍、冲击震沉与受创肢体失力表现剧痛（确需 R 级血腥须在块外写“R级血腥豁免：<理由>”）'
            )
    return warnings


# Repeated coverage is a review signal, never a shot/FOV/movement quota.
def variety_warnings(text: str) -> list[str]:
    """Conservative explicit-cut review; segments are not necessarily shots."""
    warnings = []
    for clip in parse_clips(text):
        scene = next((c for n, _, c in split_blocks(clip.body) if n == '具体情节'), '')
        segs = [s for s in split_segments(scene) if s['full']]
        shots = []
        for seg in segs:
            if not shots or re.search(r'切至|硬切|反打|切回', seg['size']):
                shots.append([])
            shots[-1].append(seg)
        signatures = []
        for shot in shots:
            # A shot changing size or move across its segments is not repeated
            # coverage merely because its opening resembles the previous shot.
            values = {(size_rank(s['size']), camera_kind(s['move'])[0]) for s in shot}
            signature = next(iter(values)) if len(values) == 1 else None
            signatures.append(signature if signature and None not in signature else None)
        for i in range(2, len(signatures)):
            if signatures[i] is not None and signatures[i] == signatures[i - 1] == signatures[i - 2]:
                warnings.append(f'{clip.name}: 单调风险待复核：明确切镜标记显示连续3个镜头景别与主运镜相同；'
                                '核观看任务、调度与停留价值，有意重复可保留，在块外记录理由；不要求增加景别、视场角或运镜')
                break
    return warnings


# Generation risks (template §1 生成风险). WARN only; each has a fallback.
WORDS_PER_SECOND = Decimal('2.5')  # natural English speech, screening only
CJK_CHARS_PER_SECOND = Decimal('5.0')  # natural Mandarin speech ceiling, screening only


def risk_warnings(text: str) -> list[str]:
    warnings = []
    for clip in parse_clips(text):
        blocks = {n: c for n, _, c in split_blocks(clip.body)}
        people = re.search(r'只有\s*(\d+)\s*人', blocks.get('角色', ''))
        in_frame = re.search(r'最多\s*(\d+)\s*人入画', blocks.get('角色', ''))
        if people and int(people.group(1)) >= 5 and not (in_frame and int(in_frame.group(1)) <= 3):
            warnings.append(f'{clip.name}: 同框 {people.group(1)} 人，模型容易混脸或丢人；多人镜头尽量 ≤3 人入画，其余人用背影或出画，并在 [角色] 写“每次最多 3 人入画”')
        for line in audio_lines(blocks.get('声音', '')):
            label = f"{clip.name} {line['start']}s-{line['end']}s"
            length = line['end'] - line['start']
            words = len(re.findall(r"[A-Za-z']+", line['text']))
            cjk_chars = len(re.findall(r'[\u4e00-\u9fff]', line['text']))
            if words and length > 0 and Decimal(words) / WORDS_PER_SECOND > length:
                warnings.append(f'{label}: 台词 {words} 个词约需 {(Decimal(words) / WORDS_PER_SECOND).quantize(Decimal("0.1"))} 秒，超过本行 {length} 秒；加长时间段或拆开')
            elif cjk_chars and length > 0 and Decimal(cjk_chars) / CJK_CHARS_PER_SECOND > length:
                warnings.append(f'{label}: 中文台词 {cjk_chars} 字约需 {(Decimal(cjk_chars) / CJK_CHARS_PER_SECOND).quantize(Decimal("0.1"))} 秒，超过本行 {length} 秒；加长时间段或拆开')
        for seg in split_segments(blocks.get('具体情节', '')):
            if not seg['full']:
                continue
            label = f"{clip.name} {seg['start']}s-{seg['end']}s"
            picture = ' '.join(seg['fields'].get('摄影', []))
            if re.search(r'屏幕里|屏幕中|取景框里|画面里的画面|镜子里|倒影里', picture):
                warnings.append(f'{label}: 画中画（屏幕/镜子/倒影里的人物）容易出错；备选：只拍屏幕的光照在脸上，或切到被拍的人')
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', required=True, type=Path)
    parser.add_argument('--duration', type=positive_duration, help='单 Clip 预期时长（秒，硬上限30秒）')
    parser.add_argument('--dialogue-source', type=Path, help='同范围对白真值稿，台词用「」')
    args = parser.parse_args()
    try:
        if args.duration is not None and (not args.duration.is_finite() or args.duration <= 0):
            raise ValueError('时长必须是有限正数')
        raw_text = args.file.read_text(encoding='utf-8-sig')
        source = args.dialogue_source.read_text(encoding='utf-8-sig') if args.dialogue_source else None
        failures, count = check_document(raw_text, args.duration, source)
    except (OSError, UnicodeError, ValueError, InvalidOperation) as exc:
        print(f'INPUT ERROR: {exc}', file=sys.stderr)
        return 2
    for error in failures:
        print(f'FAIL: {error}')
    if not failures:
        for warning in boundary_warnings(raw_text):
            print(f'WARN: {warning}')
    print(f'{"FAIL" if failures else "PASS"}: {count} Clip；仅文本契约检查，语义/绑定/生成结果未验收。')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
