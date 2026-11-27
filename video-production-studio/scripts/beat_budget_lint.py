#!/usr/bin/env python3
"""Check a locked edit-beat budget against actual current prompt shots.

Checks hashes, ranges, complete edit/source coverage, budget conservation and
explicit event dependencies. Does NOT judge dramatic beats, pressure, acting,
physical plausibility, clip compatibility or whether omissions are appropriate.
Uses the current video-production-studio parser; no inference of beat IDs from prose.
"""
from pathlib import Path
from decimal import Decimal, InvalidOperation
import argparse, hashlib, json, sys
import director_contract_lint as contract
import shot_rhythm_lint as rhythm


def number(value):
    if isinstance(value, bool):
        raise ValueError('boolean is not a time')
    try:
        n = Decimal(str(value))
    except InvalidOperation as e:
        raise ValueError('invalid time') from e
    if not n.is_finite():
        raise ValueError('nonfinite time')
    return n


def interval(value):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError('range must be [start, end]')
    a, b = map(number, value)
    if not 0 <= a < b:
        raise ValueError('range must be nonnegative and positive-length')
    return a, b


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def partitions(ranges, start, end, label, errors):
    cursor = start
    for a, b in sorted(ranges):
        if a != cursor:
            errors.append(label + ': gap/overlap at ' + str(cursor))
        cursor = b
    if cursor != end:
        errors.append(label + ': coverage ends at ' + str(cursor) + ', expected ' + str(end))


def meaningful(value):
    return isinstance(value, str) and bool(value.strip())


def validate(documents, plan):
    """documents: {plan-relative path/name: final prompt text}; errors, stats."""
    errors, warnings = [], []
    if not isinstance(plan, dict):
        return ['plan must be an object'], {}
    if plan.get('schema_version') != 1:
        errors.append('unsupported beat-budget schema_version')
    if plan.get('state') != 'locked':
        errors.append('plan must be locked before prompt compilation')
    for field in ('version', 'scope'):
        if not meaningful(plan.get(field)):
            errors.append('missing ' + field)
    try:
        duration = number(plan['scene_duration_seconds'])
        if duration <= 0:
            raise ValueError('scene duration must be positive')
        beats = plan['beats']
        mappings = plan['shot_mapping']
        scope = plan['clip_scope']
        hashes = plan['prompt_sha256']
        if not isinstance(scope, list) or not scope or len(scope) != len(set(scope)):
            raise ValueError('clip_scope must be a nonempty unique list')
        if not isinstance(beats, list) or not beats or not isinstance(mappings, list) or not mappings:
            raise ValueError('beats and shot_mapping must be nonempty lists')
        if not isinstance(hashes, dict) or set(hashes) != set(documents):
            raise ValueError('prompt_sha256 keys must match provided documents')
    except (KeyError, TypeError, ValueError) as e:
        return errors + ['invalid plan header: ' + str(e)], {}
    shots, clips = {}, {}
    for name, text in documents.items():
        if hashes.get(name) != digest(text):
            errors.append(name + ': final prompt hash drift')
        try:
            failures, _ = contract.check_document(text)
            errors.extend(name + ': ' + f for f in failures)
            for c in contract.parse_clips(text):
                if c.name not in scope:
                    continue
                if c.name in clips:
                    errors.append(c.name + ': duplicate clip across inputs')
                extracted = [s for s in rhythm.extract_shots(text) if s['clip_id'] == c.name]
                if not extracted:
                    errors.append(c.name + ': no parsed shots')
                    continue
                clips[c.name] = number(extracted[-1]['end'])
                for s in extracted:
                    shots[c.name, s['shot_id']] = (number(s['start']), number(s['end']))
        except (ValueError, KeyError, TypeError) as e:
            errors.append(name + ': parse error: ' + str(e))
    if set(clips) != set(scope):
        errors.append('clip_scope missing from actual prompts: ' + repr(sorted(set(scope) - set(clips))))
    by_beat, beat_ranges = {}, []
    for i, beat in enumerate(beats):
        try:
            bid = beat['id']
            if not meaningful(bid) or bid in by_beat:
                raise ValueError('invalid/duplicate beat id')
            a, b = interval(beat['edit_range'])
            if number(beat['budget_seconds']) != b - a:
                errors.append(bid + ': budget_seconds differs from locked range')
            if b > duration:
                errors.append(bid + ': beat outside scene budget')
            for field in ('change', 'timing_basis'):
                if not meaningful(beat.get(field)):
                    errors.append(bid + ': missing ' + field)
            for field in ('required', 'omit', 'parallel'):
                values = beat.get(field)
                if not isinstance(values, list) or not values or not all(meaningful(v) for v in values):
                    errors.append(bid + ': ' + field + ' must contain concrete text or explicit none/not applicable')
            if beat.get('urgent') is True and not meaningful(beat.get('pressure')):
                errors.append(bid + ': urgent beat requires pressure evidence')
            by_beat[bid] = (a, b)
            beat_ranges.append((a, b))
        except (KeyError, TypeError, ValueError) as e:
            errors.append('beat ' + str(i + 1) + ': ' + str(e))
    partitions(beat_ranges, Decimal(0), duration, 'scene beats', errors)
    edit_ranges, source_ranges = [], {cid: [] for cid in clips}
    beat_usage = {bid: [] for bid in by_beat}
    used_shots = set()
    for i, mapping in enumerate(mappings):
        try:
            cid, sid, bid = mapping['clip_id'], mapping['shot_id'], mapping['beat_id']
            if isinstance(sid, bool) or not isinstance(sid, int):
                raise ValueError('shot_id must be an integer')
            key = (cid, sid)
            if key not in shots or bid not in by_beat:
                raise ValueError('unknown clip/shot/beat')
            sa, sb = interval(mapping['source_range'])
            ea, eb = interval(mapping['edit_range'])
            if sb - sa != eb - ea:
                errors.append(f'mapping {i+1}: source/edit duration differs (speed changes need explicit separate workflow)')
            a, b = shots[key]
            if not a <= sa < sb <= b:
                errors.append(f'mapping {i+1}: source range outside actual shot')
            ba, bb = by_beat[bid]
            if not ba <= ea < eb <= bb:
                errors.append(f'mapping {i+1}: time spills beyond locked beat ' + bid)
            if eb > duration:
                errors.append(f'mapping {i+1}: edit beyond scene budget')
            edit_ranges.append((ea, eb)); source_ranges[cid].append((sa, sb))
            beat_usage[bid].append((ea, eb)); used_shots.add(key)
        except (KeyError, TypeError, ValueError) as e:
            errors.append('mapping ' + str(i + 1) + ': ' + str(e))
    partitions(edit_ranges, Decimal(0), duration, 'final edit', errors)
    for bid, (a, b) in by_beat.items():
        partitions(beat_usage[bid], a, b, 'beat ' + bid, errors)
    # Unused raw material is declared, never counted as story padding.
    excluded_ranges = plan.get('excluded_source_ranges', [])
    if not isinstance(excluded_ranges, list):
        errors.append('excluded_source_ranges must be a list')
        excluded_ranges = []
    for i, handle in enumerate(excluded_ranges):
        try:
            cid = handle['clip_id']; a, b = interval(handle['source_range'])
            if cid not in clips or b > clips[cid] or not meaningful(handle.get('reason')):
                raise ValueError('unknown clip/out-of-bounds/missing reason')
            source_ranges[cid].append((a, b))
        except (KeyError, TypeError, ValueError) as e:
            errors.append('excluded source ' + str(i + 1) + ': ' + str(e))
    for cid, end in clips.items():
        partitions(source_ranges[cid], Decimal(0), end, 'source ' + cid, errors)
    # Optional explicitly planned story clock. Parallel lanes may overlap;
    # a dependency means finish-to-start, not a semantic inference from prose.
    events = plan.get('events', [])
    if not isinstance(events, list):
        errors.append('events must be a list'); events = []
    event_index = {}
    for i, e in enumerate(events):
        try:
            eid = e['id']; interval(e['story_range'])
            if not meaningful(eid) or eid in event_index or not meaningful(e.get('lane')):
                raise ValueError('invalid id/lane or duplicate event')
            if not isinstance(e.get('depends_on', []), list):
                raise ValueError('depends_on must be a list')
            event_index[eid] = e
        except (KeyError, TypeError, ValueError) as ex:
            errors.append('event ' + str(i + 1) + ': ' + str(ex))
    for eid, e in event_index.items():
        a, _ = interval(e['story_range'])
        for dep in e.get('depends_on', []):
            if not isinstance(dep, str) or dep not in event_index:
                errors.append(eid + ': unknown dependency ' + str(dep))
            elif a < interval(event_index[dep]['story_range'])[1]:
                errors.append(eid + ': starts before dependency completes: ' + str(dep))
    stats = dict(scene_seconds=str(duration), beats=len(beats), mapped_shots=len(used_shots), clips=len(clips),
                 generated_seconds=str(sum(clips.values())), excluded_seconds=str(sum(b-a for rs in source_ranges.values() for a,b in rs)-sum(b-a for a,b in edit_ranges)),
                 scope='arithmetic/hash/mapping only; no semantic, acting or media validation')
    return errors, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    input_error = False
    try:
        plan = json.loads(args.plan.read_text(encoding='utf-8-sig'))
        # Only explicitly named local inputs; no network or guessed file search.
        documents = {name: (args.plan.parent / name).read_text(encoding='utf-8-sig') for name in plan['prompt_sha256']}
        errors, stats = validate(documents, plan)
    except (OSError, UnicodeError, ValueError, TypeError, KeyError) as e:
        errors, stats = ['input unavailable/invalid: ' + str(e)], {}
        input_error = True
    if args.report:
        args.report.write_text(json.dumps(dict(state='failed' if errors else 'passed_budget_arithmetic_only', errors=errors, stats=stats), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for error in errors:
        print('FAIL:', error)
    if not errors:
        print('PASS: locked beat budget/mapping; not semantic or media validation:', stats)
    return 2 if input_error else (1 if errors else 0)


if __name__ == '__main__':
    sys.exit(main())
