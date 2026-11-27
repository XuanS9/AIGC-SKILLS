#!/usr/bin/env python3
"""Validate line-by-line proofreading coverage bound to a final prompt file."""
from __future__ import annotations
import argparse
import hashlib
import json
import director_contract_lint as contract
import shot_rhythm_lint as rhythm
import sys
from pathlib import Path

def units_for(text: str, kind: str) -> dict[str, str]:
    if not text.strip():
        raise ValueError('最终文件不能为空')
    if kind == 'clip':
        starts = contract.outside_clip_starts(text)
        if not starts:
            raise ValueError('未找到 Clip 标题')
        units = {}
        for i, (start, unit_id) in enumerate(starts):
            end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
            if unit_id in units:
                raise ValueError(f'Clip 编号重复：{unit_id}')
            units[unit_id] = text[start:end].rstrip()
        return units
    if kind == 'whole':
        return {'whole': text}
    raise ValueError(f'不支持的覆盖粒度：{kind}')


def digest(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


SHOT_EVIDENCE_FIELDS = ('view', 'trigger', 'performance', 'response', 'end_state',
                        'readability', 'timing')
OPTIONAL_SHOT_FIELDS = {'trigger', 'performance', 'response'}


def shot_review_errors(prompt: str, manifest: dict, expected: list[str]) -> list[str]:
    """Validate evidence coverage/anchors only; never infer acting quality."""
    if manifest.get('unit_kind') != 'clip':
        return ['逐镜审阅要求unit_kind: clip']
    errors = []
    contract_errors, _ = contract.check_document(prompt)
    errors.extend('逐镜输入契约：' + e for e in contract_errors)
    shots = rhythm.extract_shots(prompt)
    clip_scenes = {c.name: next((v for n, _, v in contract.split_blocks(c.body)
                                if n == '具体情节'), '')
                   for c in contract.parse_clips(prompt)}
    clip_audios = {c.name: next((v for n, _, v in contract.split_blocks(c.body)
                                if n == '声音'), '')
                   for c in contract.parse_clips(prompt)}
    for cid in expected:
        actual = {s['shot_id']: s for s in shots if s['clip_id'] == cid}
        if not actual:
            errors.append(f'{cid}：最终正文没有可审阅镜头')
        review = manifest.get('reviews', {}).get(cid, {})
        rows = review.get('shot_reviews') if isinstance(review, dict) else None
        if not isinstance(rows, list) or not rows:
            errors.append(f'{cid}：缺少非空shot_reviews逐镜审阅')
            continue
        seen = set()
        for row in rows:
            if not isinstance(row, dict):
                errors.append(f'{cid}：逐镜审阅须为对象'); continue
            sid = row.get('shot_id')
            if type(sid) is not int or sid not in actual or sid in seen:
                errors.append(f'{cid}：逐镜编号缺失、重复或不存在：{sid!r}'); continue
            seen.add(sid)
            label = f'{cid}/{sid}'
            if row.get('status') != 'reviewed':
                errors.append(label + '：逐镜状态须为reviewed')
            if not isinstance(row.get('findings'), list) or row['findings']:
                errors.append(label + '：缺少findings或尚有未解决发现')
            if not isinstance(row.get('decision'), str) or not row['decision'].strip():
                errors.append(label + '：缺少保留或修复后的判断')
            for field in SHOT_EVIDENCE_FIELDS:
                value = row.get(field)
                if not isinstance(value, dict):
                    errors.append(label + '：缺少' + field + '证据'); continue
                if 'not_applicable' in value:
                    reason = value['not_applicable']
                    if (field not in OPTIONAL_SHOT_FIELDS or not isinstance(reason, str)
                            or not reason.strip() or set(value) != {'not_applicable'}):
                        errors.append(label + '：非法不适用声明：' + field)
                    continue
                evidence, assessment = value.get('evidence'), value.get('assessment')
                headers = '\n'.join(m.group(0).strip() for m in contract.SEGMENT.finditer(clip_scenes[cid])
                                    if actual[sid]['start'] <= float(m.group(1))
                                    and float(m.group(2)) <= actual[sid]['end'])
                audio_hits = '\n'.join(
                    m.group(0).strip() for m in contract.AUDIO_LINE.finditer(clip_audios.get(cid, ''))
                    if float(m.group(1)) < actual[sid]['end'] and float(m.group(2)) > actual[sid]['start']
                )
                source = headers + '\n' + actual[sid]['content'] + ('\n' + audio_hits if audio_hits else '')
                if (not isinstance(evidence, str) or len(evidence.strip()) < 4
                        or evidence not in source):
                    errors.append(label + '：' + field + '引文不在本镜最终正文（且至少4字符）')
                if not isinstance(assessment, str) or not assessment.strip():
                    errors.append(label + '：缺少' + field + '判断依据')
        if seen != set(actual):
            errors.append(f'{cid}：逐镜覆盖不完整；缺少={sorted(set(actual) - seen)}')
    return errors


def validate(prompt_path: Path, manifest_path: Path, require_shot_reviews: bool = False) -> list[str]:
    prompt = prompt_path.read_text(encoding='utf-8-sig')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    if not isinstance(manifest, dict):
        raise ValueError('manifest 必须是JSON对象')
    errors = []
    kind = manifest.get('unit_kind')
    units = units_for(prompt, kind)
    expected = manifest.get('expected_units')
    entries = manifest.get('reviews')
    mode = manifest.get('coverage_mode', 'complete')
    if (not isinstance(expected, list) or not expected
            or any(not isinstance(v, str) or not v.strip() for v in expected)
            or len(expected) != len(set(expected))):
        return ['expected_units 必须是非空、无重复的字符串条目列表']
    if mode not in ('complete', 'scoped'):
        return ['coverage_mode 必须为 complete 或 scoped']
    if mode == 'complete' and set(expected) != set(units):
        missing = sorted(set(units) - set(expected))
        extra = sorted(set(expected) - set(units))
        errors.append(f'完整覆盖范围与最终文件不一致；未纳入={missing}，不存在={extra}')
    elif mode == 'scoped' and (not isinstance(manifest.get('scope'), str)
                               or not manifest['scope'].strip()
                               or not set(expected) <= set(units)):
        errors.append('限定范围复查须说明scope，且expected_units必须是最终文件条目子集')
    if not isinstance(entries, dict):
        return errors + ['reviews 必须是按条目ID索引的对象']
    for unit_id in expected:
        entry = entries.get(unit_id)
        if not isinstance(entry, dict):
            errors.append(f'{unit_id}：缺少逐条复查记录')
            continue
        if entry.get('status') != 'reviewed':
            errors.append(f'{unit_id}：状态不是 reviewed')
        if not isinstance(entry.get('summary'), str) or not entry['summary'].strip():
            errors.append(f'{unit_id}：缺少逐条结论')
        if not isinstance(entry.get('findings'), list):
            errors.append(f'{unit_id}：findings 必须是列表（无发现时用空列表）')
        elif entry['findings']:
            errors.append(f'{unit_id}：尚有未解决的 Clip 级发现项（findings 须清零后再签通过）')
        if unit_id in units and entry.get('sha256') != digest(units[unit_id]):
            errors.append(f'{unit_id}：提示词内容已变或哈希不匹配，复查记录失效')
    undeclared = sorted(set(entries) - set(expected))
    if undeclared:
        errors.append(f'reviews 含范围外条目：{undeclared}')
    expected_file_hash = manifest.get('file_sha256')
    actual_file_hash = digest(prompt)
    if expected_file_hash != actual_file_hash:
        errors.append('最终文件哈希不匹配，复查记录失效')
    elif mode == 'scoped' and manifest.get('scope_file_sha256') != actual_file_hash:
        errors.append('限定范围记录未绑定当前完整文件哈希')
    if require_shot_reviews:
        errors.extend(shot_review_errors(prompt, manifest, expected))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prompt', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--require-shot-reviews', action='store_true',
                        help='完整视频逐镜证据覆盖/引文检查；不判断语义或表演质量')
    args = parser.parse_args()
    try:
        errors = validate(args.prompt, args.manifest, args.require_shot_reviews)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print('FAIL: ' + error)
        return 1
    data = json.loads(args.manifest.read_text(encoding='utf-8-sig'))
    mode = data.get('coverage_mode', 'complete')
    count = len(data['expected_units'])
    scope = '全稿覆盖记录通过' if mode == 'complete' else '所列条目复查记录通过（限定范围，非全稿）'
    if args.require_shot_reviews:
        print('逐镜审阅证据覆盖及引文通过；未自动判断表演与取景可读性。')
    print(f'PASS: {scope}；覆盖{count}条，记录绑定当前文件哈希。语义结论仍由人工负责。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
