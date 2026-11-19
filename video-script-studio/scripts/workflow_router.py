#!/usr/bin/env python3
"""Validate the Skill bundle and suggest stages; never execute Skills or write projects."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Minimum valid handoffs. The spec may add dependencies, never bypass these.
REQUIRED_HANDOFFS = {
    'intake': ('video-script-studio', set()),
    'planning': ('video-shot-director', {'intake'}),
    'assets': ('video-asset-designer', {'planning'}),
    'directing': ('video-shot-director', {'planning', 'assets'}),
    'compilation': ('seedance-prompt-compiler', {'directing', 'assets'}),
    'review': ('video-production-reviewer', {'compilation'}),
    'delivery': ('video-script-studio', {'review'}),
}


def validate_spec(spec, root=None):
    errors = []
    if not isinstance(spec, dict):
        return ['spec must be an object']
    if spec.get('schema_version') != 1:
        errors.append('unsupported schema_version')
    if spec.get('default_full_mode') != 'continuous':
        errors.append('default_full_mode must be continuous')
    skills = spec.get('skills')
    stages = spec.get('stages')
    if not isinstance(skills, dict) or len(skills) != 5:
        errors.append('skills must contain one orchestrator and four specialists')
        skills = skills if isinstance(skills, dict) else {}
    if not isinstance(stages, list) or not stages:
        return errors + ['stages must be a nonempty list']
    ids, seen = [], set()
    for stage in stages:
        if not isinstance(stage, dict):
            errors.append('each stage must be an object')
            continue
        sid = stage.get('id')
        if not isinstance(sid, str) or not sid or sid in seen:
            errors.append(f'invalid or duplicate stage id: {sid}')
            continue
        ids.append(sid)
        owner = stage.get('skill')
        if not isinstance(owner, str) or owner not in skills:
            errors.append(f'{sid}: unknown skill')
        deps = stage.get('depends_on')
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            errors.append(f'{sid}: depends_on must be a string list')
        else:
            if len(deps) != len(set(deps)) or any(d not in seen for d in deps):
                errors.append(f'{sid}: dependencies must be unique earlier stages (no cycles)')
            if sid in REQUIRED_HANDOFFS:
                required_owner, required_deps = REQUIRED_HANDOFFS[sid]
                if owner != required_owner or not required_deps <= set(deps):
                    errors.append(f'{sid}: wrong owner or missing required handoff')
        seen.add(sid)
    if ids != ['intake', 'planning', 'assets', 'directing', 'compilation', 'review', 'delivery']:
        errors.append('stage order must preserve the full workflow')
    order = {sid: i for i, sid in enumerate(ids)}
    loop = spec.get('batch_loop')
    if not isinstance(loop, dict) or not isinstance(loop.get('stages'), list) or not loop['stages']:
        errors.append('batch_loop.stages must be a nonempty list')
    elif any(not isinstance(s, str) or s not in order for s in loop['stages']):
        errors.append('batch_loop.stages must reference known stages')
    else:
        positions = [order[s] for s in loop['stages']]
        if positions != list(range(positions[0], positions[0] + len(positions))):
            errors.append('batch_loop.stages must be contiguous stages in workflow order')
        elif not {'intake', 'planning', 'review', 'delivery'}.isdisjoint(loop['stages']):
            errors.append('batch_loop must not repeat intake/planning/review/delivery per batch')
    edges = spec.get('return_edges')
    if not isinstance(edges, list):
        errors.append('return_edges must be a list')
    else:
        for edge in edges:
            if not isinstance(edge, dict) or edge.get('from') not in order or edge.get('to') not in order:
                errors.append(f'return edge must connect known stages: {edge}')
            elif order[edge['to']] >= order[edge['from']]:
                errors.append(f"return edge must point to an earlier stage: {edge['from']}->{edge['to']}")
            elif not isinstance(edge.get('when'), str) or not edge['when'].strip():
                errors.append(f"return edge needs a reason: {edge['from']}->{edge['to']}")
    changes = spec.get('changes')
    if not isinstance(changes, dict) or not changes:
        errors.append('changes must be a nonempty object')
    else:
        for change, starts in changes.items():
            if not isinstance(starts, list) or not starts or any(not isinstance(s, str) or s not in seen for s in starts):
                errors.append(f'{change}: change starts must reference known stages')
    for key in ('reference_owners', 'tool_owners'):
        mapping = spec.get(key)
        if not isinstance(mapping, dict):
            errors.append(f'{key} must be an object')
            continue
        for name, owner in mapping.items():
            if not isinstance(owner, str) or owner not in skills:
                errors.append(f'{name}: unknown owner {owner}')
            if root is not None:
                target = (root / name).resolve()
                if not target.is_relative_to(root.resolve()) or not target.is_file():
                    errors.append(f'{name}: owned file missing or outside bundle')
    limits = spec.get('limits')
    required_limits = {'advisory_only', 'no_project_writes', 'no_automatic_skill_execution',
                       'stage_impact_requires_project_evidence', 'text_review_is_not_visual_acceptance'}
    if not isinstance(limits, list) or any(not isinstance(v, str) for v in limits) or not required_limits <= set(limits):
        errors.append('missing advisory/evidence limits')
    if root is not None:
        root = root.resolve()
        entries = set()
        for name, skill in skills.items():
            if not isinstance(skill, dict) or not isinstance(skill.get('entry'), str):
                errors.append(f'{name}: missing entry')
                continue
            target = (root / skill['entry']).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                errors.append(f'{name}: Skill entry missing or outside bundle')
                continue
            entries.add(target)
            match = re.search(r'^name:\s*(.+)$', target.read_text(encoding='utf-8'), re.M)
            if not match or match.group(1).strip() != name:
                errors.append(f'{name}: frontmatter name mismatch')
        actual_entries = {root / 'SKILL.md', *(root / 'skills').glob('*/SKILL.md')}
        if entries != actual_entries:
            errors.append('Skill entry mapping does not cover exactly the bundle entries')
        refs = {p.relative_to(root).as_posix() for p in (root / 'references').rglob('*') if p.is_file()}
        tools = {p.relative_to(root).as_posix() for p in (root / 'scripts').glob('*.py')}
        for key, actual in (('reference_owners', refs), ('tool_owners', tools)):
            declared = set(spec.get(key, {}))
            if declared != actual:
                errors.append(f'{key}: missing={sorted(actual-declared)}, extra={sorted(declared-actual)}')
    return errors


def affected_stages(spec, starts):
    """Forward dependency closure only; the caller narrows actual objects using project evidence."""
    known = {s['id'] for s in spec['stages']}
    if not set(starts) <= known:
        raise ValueError('unknown starting stage')
    affected = set(starts)
    for stage in spec['stages']:
        if any(d in affected for d in stage['depends_on']):
            affected.add(stage['id'])
    return [s for s in spec['stages'] if s['id'] in affected]


def suggest(spec, action, change=None, scope=None):
    errors = validate_spec(spec)
    if errors:
        raise ValueError('; '.join(errors))
    if action == 'full':
        stages = spec['stages']
        status = 'planned-not-executed'
    elif action == 'revise':
        if change not in spec['changes']:
            raise ValueError('unknown change category')
        if not isinstance(scope, str) or not scope.strip():
            raise ValueError('revision requires a nonempty scope')
        stages = affected_stages(spec, spec['changes'][change])
        status = 'pending-review-not-forced-rewrite'
    else:
        raise ValueError('unknown action')
    return {
        'action': action,
        'mode': spec['default_full_mode'],
        'change': change,
        'scope': scope.strip() if isinstance(scope, str) else None,
        'stages': [dict(s, entry=spec['skills'][s['skill']]['entry'], status=status) for s in stages],
        'batch_loop': [s for s in spec['batch_loop']['stages'] if s in {x['id'] for x in stages}],
        'return_edges': [e for e in spec['return_edges'] if e['from'] in {x['id'] for x in stages}],
        'limits': spec['limits'],
        'note': 'Advice only. Read project versions/references/seams to narrow impact; no Skill or external tool was executed.',
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec', type=Path, default=ROOT / 'workflow-spec.json')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--action', choices=('full', 'revise'))
    parser.add_argument('--change')
    parser.add_argument('--scope')
    args = parser.parse_args(argv)
    try:
        spec = json.loads(args.spec.read_text(encoding='utf-8'))
        errors = validate_spec(spec, ROOT)
        if errors:
            raise ValueError('; '.join(errors))
        if args.check:
            result = {'status': 'pass', 'skills': len(spec['skills']), 'stages': len(spec['stages']),
                      'batch_loop': spec['batch_loop']['stages'], 'return_edges': len(spec['return_edges']),
                      'owned_references': len(spec['reference_owners']),
                      'limits': spec['limits']}
        else:
            result = suggest(spec, args.action, args.change, args.scope)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'fail', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
