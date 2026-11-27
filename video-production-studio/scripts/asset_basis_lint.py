#!/usr/bin/env python3
"""Literal checks for asset design-basis records and standalone scene/character prompt files.

Checks, per C/B/P/S asset in asset-registry.json (or per section in --scenes / --characters):
  - a design_basis record exists, with the required keys for its type;
  - every design_basis item has non-empty text and a source (a citation,
    "推导", or "不适用：<reason>");
  - every script_features entry has feature/scene/where, and where is
    base | video | state:<name> with <name> present in state_plan;
  - features marked base appear literally in the asset's copyable prompt
    body, not only in surrounding design notes; state features point to a
    named state_plan entry (state image content is not checked);
  - the asset's prompt block carries no external film/series style anchor;
  - non-blocking craft WARNs for C (character) and S (scene) prompt bodies.

It does not judge whether a derivation is right or whether an image fits the
story. Exit 0 = no FAIL; 1 = FAIL; 2 = input error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED = {
    'C': ('world', 'identity', 'traces', 'origin', 'personality'),
    'B': ('world', 'identity', 'traces'),
    'P': ('world', 'identity', 'traces', 'origin'),
    'S': ('world', 'identity', 'traces', 'origin'),
}
NAME_ANCHOR = re.compile(r'《[^》]{1,40}》[^，。,\n]{0,24}(质感|风格|画风|色调|影像|摄影|美术|感)')
EN_ANCHOR = re.compile(r'\b(in the style of|inspired by|à la)\b', re.I)
SCENE_FUTURE_LEAK = re.compile(
    r'不提前(?:出现|燃烧|烧毁|着火|倒塌|毁坏|打开|开启)|'
    r'只有(?:战斗|后续|剧情|被).{0,18}才(?:露出|出现|打开|倒塌|变成)|战斗中才'
)
SCENE_CLOSING_CLAUSE = re.compile(
    r'(?:^|[。\n，,;；])\s*(?:纯环境空场底图|空场环境底图|整张图只有|无人物|无文字)[^\n。]*[。.]?\s*$'
)
SCENE_NEGATIVES = re.compile(
    r'不(?:出现|能|要|把|以|靠|用|放|铺|跨|提前|发光|自发光|作为|是|算|摆|照|遮|透|提供|构成)|'
    r'不得|绝不|禁止|并非'
)
SCENE_INVISIBLE_DUMP = re.compile(
    r'主视线被.{0,10}遮住|画面外.{0,8}(?:出口|通道|入口)|图外.{0,8}(?:出口|通道|入口)|容单人.{0,10}(?:侧身|屈肩|通过)'
)
SCENE_FLAT_ENUM = re.compile(r'[^，。；;\n、]{1,14}(?:、[^，。；;\n、]{1,14}){4,}')
SCENE_COMPOSITION_CUES = re.compile(
    r'远景|全景|广角|中景|仰拍|俯拍|俯视|仰视|低机位|高位|平视|地平线|前景|纵深|透视|贴地|斜看|单点|框景|剪影|俯瞰'
)
SCENE_FIXTURE_TERMS = re.compile(
    r'壁灯|油灯|吊灯|灯笼|路灯|街灯|火把|火盆|火堆|篝火|烛台|蜡烛|灯点|火苗'
)
FIXED_ARCH_LIGHT_ALLOW = re.compile(r'固定实景光源|建筑固定灯具|固定建筑灯具|建筑固有灯具')
NEGATION_PREFIX = re.compile(r'(?:没有|不含|不见|排除|去除|不出现|不带|不放|不摆|无需|并非|禁止|无(?:可见|任何|半点|一盏|一处|[壁油吊灯路街火篝烛明])|非(?=[壁油吊灯]))')
CHAR_GENERIC_FACE = re.compile(
    r'椭圆脸|颧骨清楚|下颌柔和|鼻梁略高|鼻尖圆钝|下唇略丰满|五官端正|五官清秀|五官精致|面容普通|长相普通|端庄秀丽'
)
CHAR_ABSTRACT_LABELS = re.compile(
    r'高辨识度|一眼记住|极具特色|很有特点|充满故事感|有故事感|气场强大|霸气外露|反派气质|主角光环|惊艳绝伦|阴险狡诈|温柔善良|坚毅果敢'
)
CHAR_GENERIC_BODY = re.compile(
    r'身材匀称|体型适中|体型中等|身材标准|体型普通|中等身材'
)
CHAR_CONCRETE_BODY = re.compile(
    r'骨架|肩胯|躯干|腰腹|肩线|宽肩|窄肩|驼背|肩背|宽厚|干瘦|肥壮|魁梧|高挑'
)


def check_character_prompt_craft(body: str) -> list[str]:
    """Return non-blocking craft warnings for character (C) prompt bodies."""
    warns: list[str] = []
    face_hits = sorted(set(CHAR_GENERIC_FACE.findall(body)))
    if len(face_hits) >= 3:
        warns.append(
            f'char-generic-face-laundry: 角色面部含 {len(face_hits)} 处均质平均脸套话（{"、".join(face_hits[:4])}），建议换为 1–2 个强剪影发型、鲜明骨相或叙事面标'
        )
    label_hits = sorted(set(CHAR_ABSTRACT_LABELS.findall(body)))
    if label_hits:
        warns.append(
            f'char-abstract-label-dump: 角色复制正文含抽象标签（{"、".join(label_hits[:4])}），请转为可见大轮廓、色块或穿戴结构'
        )
    body_hit = CHAR_GENERIC_BODY.search(body)
    if body_hit and not CHAR_CONCRETE_BODY.search(body):
        warns.append(
            f'char-generic-body-only: 角色体型仅写泛化词“{body_hit.group(0)}”，请补充骨架体量、肩腰腿比例与衣形撑起关系'
        )
    return warns


def check_scene_prompt_craft(body: str) -> list[str]:
    """Return non-blocking craft warnings for scene (S) prompt bodies."""
    warns: list[str] = []
    future = SCENE_FUTURE_LEAK.search(body)
    if future:
        warns.append(
            f'scene-future-plot-leak: 场景底图含未来时序/条件破坏表述“{future.group(0)}”，请移入状态图或视频正文'
        )
    cleaned = body.strip()
    for _ in range(3):
        stripped = SCENE_CLOSING_CLAUSE.sub('', cleaned).strip()
        if stripped == cleaned:
            break
        cleaned = stripped
    neg_hits = SCENE_NEGATIVES.findall(cleaned)
    if len(neg_hits) >= 5:
        warns.append(
            f'scene-dense-negatives: 场景正文含 {len(neg_hits)} 处否定排错措辞，建议改写为正向可见画面与大剪影光影'
        )
    invisible = SCENE_INVISIBLE_DUMP.search(body)
    if invisible:
        warns.append(
            f'scene-invisible-layout-dump: 场景正文夹带不可见区域或微通行规格“{invisible.group(0)}”，请留在总表 layout 或局部图'
        )
    if len(cleaned) >= 80 and SCENE_FLAT_ENUM.search(cleaned) and not SCENE_COMPOSITION_CUES.search(body):
        warns.append(
            'scene-flat-noun-stack: 场景正文并列堆叠 5 项以上名词且缺少机位/地平线/景深构图词，建议按 1 主体＋2–3 大结构做减法并先定视角与三层景深'
        )
    fixture_hits: list[str] = []
    if not FIXED_ARCH_LIGHT_ALLOW.search(body):
        for match in SCENE_FIXTURE_TERMS.finditer(cleaned):
            prefix = re.split(r'[，。；;\n]', cleaned[max(0, match.start() - 40):match.start()])[-1]
            if not NEGATION_PREFIX.search(prefix) and match.group(0) not in fixture_hits:
                fixture_hits.append(match.group(0))
    if fixture_hits:
        warns.append(
            f'scene-visible-fixture-leak: 场景正文含可见灯具或明火词（{"、".join(fixture_hits[:4])}）；'
            '可移动/临时灯火应归视频或独立道具；若属跨Clip不变的建筑固定实景光源，请注明“固定实景光源/建筑固定灯具”'
        )
    return warns


def _outside_headings(text: str) -> list[re.Match]:
    """Find #..### headings outside fenced code blocks."""
    heads: list[re.Match] = []
    marker = None
    offset = 0
    for line in text.splitlines(keepends=True):
        stripped = line.rstrip('\r\n')
        if marker is None:
            op = re.match(r'^[ \t]*(`{3,}|~{3,})([^\r\n]*)', stripped)
            if op:
                marker = op.group(1)
            else:
                hm = re.match(r'^(#{1,3}) (.+)$', stripped)
                if hm:
                    heads.append((offset, offset + len(stripped), hm.group(2).strip(), stripped))
        elif re.fullmatch(r'[ \t]*' + re.escape(marker[0]) + '{' + str(len(marker)) + r',}[ \t]*', stripped):
            marker = None
        offset += len(line)
    return heads


def extract_prompt_sections(text: str, default_label: str) -> list[tuple[str, str]]:
    """Extract (label, prompt_body) pairs from a markdown prompt file without requiring a registry."""
    heads = _outside_headings(text)
    has_fences = bool(re.search(r'(?m)^[ \t]*(?:`{3,}|~{3,})', text))
    if not heads:
        body = prompt_body(text).strip()
        return [(default_label, body)] if body else []

    sections: list[tuple[str, str]] = []
    for i, (h_start, h_end, label, _) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        section = text[h_start:end]
        if has_fences:
            if not re.search(r'(?im)^[ \t]*(?:`{3,}|~{3,})[ \t]*(?:text|plaintext|txt)?[ \t]*$', section):
                continue
            body = prompt_body(section).strip()
        else:
            body = text[h_end:end].strip()
        if body:
            sections.append((label, body))
    return sections


def _check_standalone_file(path: Path, craft_fn) -> list[tuple[str, str, str]]:
    text = path.read_text(encoding='utf-8-sig')
    findings: list[tuple[str, str, str]] = []
    for label, body in extract_prompt_sections(text, path.name):
        hit = NAME_ANCHOR.search(body) or EN_ANCHOR.search(body)
        if hit:
            findings.append(('FAIL', label, f'external style anchor in prompt: "{hit.group(0)}"'))
        for warn_msg in craft_fn(body):
            findings.append(('WARN', label, warn_msg))
    return findings


def check_scenes_file(scenes_path: Path) -> list[tuple[str, str, str]]:
    """Run style-anchor and scene-craft checks directly on a scenes markdown/text file."""
    return _check_standalone_file(scenes_path, check_scene_prompt_craft)


def check_characters_file(chars_path: Path) -> list[tuple[str, str, str]]:
    """Run style-anchor and character-craft checks directly on a characters markdown/text file."""
    return _check_standalone_file(chars_path, check_character_prompt_craft)


def asset_type(asset: dict) -> str | None:
    kind = asset.get('type') or asset.get('category')
    if isinstance(kind, str) and kind[:1].upper() in REQUIRED:
        return kind[:1].upper()
    return None


def prompt_block(text: str, asset: dict) -> str | None:
    """Return the prompt section for this asset: from its heading to the next heading."""
    handle = asset.get('handle', '')
    name = asset.get('name', '')
    view_ids = [
        v.get('image_id') for v in (asset.get('view_plan') or [])
        if isinstance(v, dict) and isinstance(v.get('image_id'), str)
    ]
    handle_pat = re.compile(re.escape(handle) + r'(?![\w\u4e00-\u9fff-])') if handle else None
    heads = _outside_headings(text)
    for i, (h_start, _, _, line) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        if (handle_pat and handle_pat.search(line)) or (name and f'{name}@' in line):
            return text[h_start:end]
        if any(re.search(rf'(?<![\w-]){re.escape(vid)}(?![\w-])', line) for vid in view_ids):
            return text[h_start:end]
    return None


def prompt_body(section: str) -> str:
    """Use text/plaintext/txt/unlabelled fences when present; preserve unfenced legacy text.

    Empty or other-language fences must not make design notes count as image
    instructions. Semantic source fidelity and feature visibility remain manual.
    """
    blocks, current = [], []
    marker = None
    language = ''
    fenced = False
    for line in section.splitlines(keepends=True):
        if marker is None:
            opening = re.match(r'^[ \t]*(`{3,}|~{3,})([^\r\n]*)', line)
            if opening:
                marker, language = opening.group(1), opening.group(2).strip().lower()
                fenced = True
                current = []
        elif re.fullmatch(r'[ \t]*' + re.escape(marker[0]) +
                          '{' + str(len(marker)) + r',}[ \t]*', line.rstrip('\r\n')):
            if language in ('', 'text', 'plaintext', 'txt'):
                blocks.append(''.join(current))
            marker = None
        else:
            current.append(line)
    return '\n'.join(blocks) if fenced else section


def check(registry: dict, root: Path, only=None) -> list[tuple[str, str, str]]:
    """only: optional handles/names of this round's new or changed assets; others are skipped."""
    if not isinstance(registry, dict) or not isinstance(registry.get('assets', []), list):
        return [('FAIL', 'registry', 'invalid registry structure: expected object with assets list')]
    findings = []
    wanted = {str(x).strip() for x in only or [] if str(x).strip()}
    for asset in registry.get('assets', []):
        if not isinstance(asset, dict):
            findings.append(('FAIL', 'registry', 'asset entry must be an object'))
            continue
        if wanted and not ({asset.get('handle'), asset.get('name')} & wanted):
            continue
        kind = asset_type(asset)
        if kind is None:
            continue
        label = asset.get('handle') or asset.get('name') or '?'
        basis = asset.get('design_basis')
        if not isinstance(basis, dict):
            findings.append(('FAIL', label, 'missing design_basis'))
            continue
        for key in REQUIRED[kind]:
            item = basis.get(key)
            if not isinstance(item, dict) or not str(item.get('text', '')).strip():
                findings.append(('FAIL', label, f'design_basis.{key}: missing text'))
                continue
            source = str(item.get('source', '')).strip()
            if not source:
                findings.append(('FAIL', label, f'design_basis.{key}: missing source'))
            elif source.startswith('不适用') and not re.match(r'不适用[：:]\s*\S', source):
                findings.append(('FAIL', label, f'design_basis.{key}: 不适用 needs a reason'))
            elif source == '推导':
                findings.append(('WARN', label, f'design_basis.{key}: derived, confirm with user'))

        raw_states = asset.get('state_plan')
        states = {s.get('state') for s in raw_states if isinstance(s, dict)} if isinstance(raw_states, list) else set()
        text = None
        if asset.get('prompt_file'):
            path = root / asset['prompt_file']
            if path.is_file():
                text = prompt_block(path.read_text(encoding='utf-8-sig'), asset)
                if text is None:
                    findings.append(('FAIL', label, f'prompt block not found in {asset["prompt_file"]}'))
            else:
                findings.append(('FAIL', label, f'prompt_file not found: {asset["prompt_file"]}'))
        else:
            findings.append(('WARN', label, 'no prompt_file; base features not checked'))

        body = prompt_body(text) if text is not None else None
        raw_feats = asset.get('script_features')
        if raw_feats is None:
            raw_feats = []
        elif not isinstance(raw_feats, list):
            findings.append(('FAIL', label, 'script_features must be a list'))
            raw_feats = []
        for feat in raw_feats:
            if not isinstance(feat, dict) or not all(feat.get(k) for k in ('feature', 'scene', 'where')):
                findings.append(('FAIL', label, f'script_features entry incomplete: {feat}'))
                continue
            where = feat['where']
            if where == 'base':
                if body is not None and feat['feature'] not in body:
                    findings.append(('FAIL', label, f'feature "{feat["feature"]}" ({feat["scene"]}) not in prompt'))
            elif where.startswith('state:'):
                if where[6:] not in states:
                    findings.append(('FAIL', label, f'feature "{feat["feature"]}" points to unplanned {where}'))
            elif where != 'video':
                findings.append(('FAIL', label, f'feature "{feat["feature"]}": unknown where {where!r}'))

        if body is not None:
            hit = NAME_ANCHOR.search(body) or EN_ANCHOR.search(body)
            if hit:
                findings.append(('FAIL', label, f'external style anchor in prompt: "{hit.group(0)}"'))
            if kind == 'S':
                for warn_msg in check_scene_prompt_craft(body):
                    findings.append(('WARN', label, warn_msg))
            elif kind == 'C':
                for warn_msg in check_character_prompt_craft(body):
                    findings.append(('WARN', label, warn_msg))
    return findings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--asset-registry', type=Path,
                        help='path to asset-registry.json')
    parser.add_argument('--project-root', type=Path,
                        help='base for prompt_file paths (default: registry folder)')
    parser.add_argument('--only', action='append', metavar='HANDLE',
                        help="check only this round's new/changed asset (handle or name); repeatable")
    parser.add_argument('--scenes', type=Path,
                        help='standalone scenes prompt file (checks style anchors + scene craft WARNs)')
    parser.add_argument('--characters', type=Path,
                        help='standalone characters prompt file (checks style anchors + character craft WARNs)')
    args = parser.parse_args(argv)

    if not any((args.asset_registry, args.scenes, args.characters)):
        print('ERROR: provide at least one of --asset-registry, --scenes, or --characters', file=sys.stderr)
        return 2
    if args.only and not args.asset_registry:
        print('ERROR: --only requires --asset-registry', file=sys.stderr)
        return 2

    findings: list[tuple[str, str, str]] = []
    if args.asset_registry:
        try:
            registry = json.loads(args.asset_registry.read_text(encoding='utf-8-sig'))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            print(f'ERROR: cannot read registry: {exc}', file=sys.stderr)
            return 2
        root = args.project_root or args.asset_registry.parent
        if args.only:
            known = {a.get(k) for a in registry.get('assets', []) if isinstance(a, dict)
                     for k in ('handle', 'name')}
            unknown = [x for x in args.only if x not in known]
            if unknown:
                print(f'ERROR: --only not in registry: {unknown}', file=sys.stderr)
                return 2
        findings.extend(check(registry, root, args.only))

    for file_path, checker, kind_name in (
        (args.scenes, check_scenes_file, 'scenes'),
        (args.characters, check_characters_file, 'characters'),
    ):
        if file_path is None:
            continue
        try:
            findings.extend(checker(file_path))
        except (OSError, UnicodeError) as exc:
            print(f'ERROR: cannot read {kind_name} file: {exc}', file=sys.stderr)
            return 2

    for severity, label, message in findings:
        print(f'{severity}: {label}: {message}')
    fails = sum(1 for f in findings if f[0] == 'FAIL')
    print(f'{"FAIL" if fails else "PASS"}: {fails} FAIL, {len(findings) - fails} WARN; '
          'literal checks only, derivation quality and image fit not judged.')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
