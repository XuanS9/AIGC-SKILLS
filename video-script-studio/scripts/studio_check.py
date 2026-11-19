#!/usr/bin/env python3
"""Unified preflight runner and hash-bound review scaffolder for video-script-studio.

Runs all applicable local text/structure/preflight/rhythm/budget/manifest checks
in a single command and can scaffold SHA-256-bound review skeletons without ever
auto-filling semantic approval. Stdlib only.

Exit codes: 0 no hard failures (WARNs may remain), 1 hard failure, 2 input error.
No pass result proves acting quality, platform binding, or generated visual quality.
"""
from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import beat_budget_lint as budget_lint
import director_contract_lint as contract
import project_data_lint as project_lint
import proofread_manifest as manifest_lint
import seedance_lint as preflight
import shot_rhythm_lint as rhythm


def scaffold_manifest(prompt_path: Path, with_shot_reviews: bool = False) -> dict:
    """Build a SHA-256-bound skeleton manifest with pending status and empty evidence."""
    text = prompt_path.read_text(encoding='utf-8-sig')
    starts = contract.outside_clip_starts(text)
    unit_kind = 'clip' if starts else 'whole'
    units = manifest_lint.units_for(text, unit_kind)
    shots_by_clip: dict[str, list[dict]] = {}
    if with_shot_reviews and unit_kind == 'clip':
        for shot in rhythm.extract_shots(text):
            shots_by_clip.setdefault(shot['clip_id'], []).append(shot)

    reviews = {}
    for uid, body in units.items():
        entry: dict = {
            'status': 'pending',
            'sha256': manifest_lint.digest(body),
            'summary': '',
            'findings': [],
        }
        if with_shot_reviews and unit_kind == 'clip':
            entry['shot_reviews'] = [
                {
                    'shot_id': s['shot_id'],
                    'time_range_seconds': [s['start'], s['end']],
                    'status': 'pending',
                    'view': {'evidence': '', 'assessment': ''},
                    'trigger': {'evidence': '', 'assessment': ''},
                    'performance': {'evidence': '', 'assessment': ''},
                    'response': {'evidence': '', 'assessment': ''},
                    'end_state': {'evidence': '', 'assessment': ''},
                    'readability': {'evidence': '', 'assessment': ''},
                    'timing': {'evidence': '', 'assessment': ''},
                    'decision': '',
                    'findings': [],
                }
                for s in shots_by_clip.get(uid, [])
            ]
        reviews[uid] = entry

    return {
        'prompt_file': str(prompt_path),
        'coverage_mode': 'complete',
        'unit_kind': unit_kind,
        'file_sha256': manifest_lint.digest(text),
        'expected_units': list(units),
        'reviews': reviews,
        '_note': 'Skeleton only: every item is pending until human/agent reads final text and fills real evidence.',
    }


def scaffold_rhythm_review(prompt_path: Path) -> dict:
    """Build a SHA-256-bound skeleton for shot_rhythm_lint (>3s shots & equal runs)."""
    text = prompt_path.read_text(encoding='utf-8-sig')
    _, _, shots = rhythm.validate(text)
    long_shots = [s for s in shots if Decimal(str(s['duration'])) > rhythm.REVIEW_THRESHOLD]
    runs = []
    for clip_id in dict.fromkeys(s['clip_id'] for s in shots):
        local = [s for s in shots if s['clip_id'] == clip_id]
        i = 0
        while i < len(local):
            j = i + 1
            while j < len(local) and local[j]['duration'] == local[i]['duration']:
                j += 1
            if j - i >= rhythm.MIN_EQUAL_RUN:
                runs.append({
                    'clip_id': clip_id,
                    'shot_ids': [s['shot_id'] for s in local[i:j]],
                    'reason': '',
                })
            i = j
    return {
        'file_sha256': rhythm.digest(text),
        'shots': [
            {
                'clip_id': s['clip_id'],
                'shot_id': s['shot_id'],
                'time_range_seconds': [s['start'], s['end']],
                'content_sha256': s['content_sha256'],
                'watch_task': '',
                'timing_basis': '',
                'cut_reason': '',
            }
            for s in long_shots
        ],
        'equal_run_reviews': runs,
        '_note': 'Skeleton only: fill watch_task, timing_basis, cut_reason (>=12 chars) from real director review.',
    }


def run_all_checks(
    prompt_path: Path,
    *,
    model: str = 'seedance_2_5',
    duration: Decimal | None = None,
    dialogue_source: Path | None = None,
    asset_registry: Path | None = None,
    scenes_path: Path | None = None,
    scoped: bool = False,
    rhythm_review: Path | None = None,
    beat_plan: Path | None = None,
    manifest_path: Path | None = None,
    require_shot_reviews: bool = False,
) -> dict:
    """Run applicable studio linters and return a structured result dict."""
    text = prompt_path.read_text(encoding='utf-8-sig')
    source_text = dialogue_source.read_text(encoding='utf-8-sig') if dialogue_source else None
    results: dict[str, dict] = {}
    total_fails = 0
    total_warns = 0

    # 1. director_contract_lint
    c_fails, clip_count = contract.check_document(text, duration, source_text)
    c_warns = contract.boundary_warnings(text) if not c_fails else []
    results['director_contract'] = {
        'status': 'fail' if c_fails else 'pass',
        'clips': clip_count,
        'fails': c_fails,
        'warns': c_warns,
    }
    total_fails += len(c_fails)
    total_warns += len(c_warns)

    # 2. seedance_lint preflight
    specs = preflight.load_specs(ROOT / 'references/platform/model-specs.json')
    if model not in specs:
        raise ValueError(f'未知模型：{model}')
    registry_data = (
        preflight.load_asset_registry(asset_registry)
        if asset_registry else None
    )
    def format_finding(f) -> str:
        detail = f'{f.rule} ({f.hit})' if getattr(f, 'hit', '') else f.rule
        return f'{detail}: {f.fix}' if getattr(f, 'fix', '') else detail

    filt, struct, _ = preflight.preflight_document(text, None, specs[model], registry_data)
    s_fails = [format_finding(f) for f in filt + struct if f.severity == 'FAIL']
    s_warns = [format_finding(f) for f in filt + struct if f.severity == 'WARN']
    results['seedance_preflight'] = {
        'status': 'fail' if s_fails else 'pass',
        'model': model,
        'fails': s_fails,
        'warns': s_warns,
    }
    total_fails += len(s_fails)
    total_warns += len(s_warns)

    # 3. shot_rhythm_lint
    if not c_fails:
        r_data = json.loads(rhythm_review.read_text(encoding='utf-8-sig')) if rhythm_review else None
        r_fails, r_warns, shots = rhythm.validate(
            text, review=r_data, strict_review=bool(rhythm_review)
        )
        results['shot_rhythm'] = {
            'status': 'fail' if r_fails else 'pass',
            'shots': len(shots),
            'strict': bool(rhythm_review),
            'fails': r_fails,
            'warns': r_warns,
        }
        total_fails += len(r_fails)
        total_warns += len(r_warns)
    else:
        results['shot_rhythm'] = {
            'status': 'skipped',
            'reason': '契约检查失败，先修复契约错误后再查节奏',
            'fails': [],
            'warns': [],
        }

    # 4. beat_budget_lint (optional)
    if beat_plan:
        b_fails, b_warns, _ = budget_lint.validate(beat_plan)
        results['beat_budget'] = {
            'status': 'fail' if b_fails else 'pass',
            'fails': b_fails,
            'warns': b_warns,
        }
        total_fails += len(b_fails)
        total_warns += len(b_warns)

    # 5. project_data_lint (optional when asset_registry supplied)
    if asset_registry:
        raw_registry = json.loads(asset_registry.read_text(encoding='utf-8-sig'))
        scene_text = scenes_path.read_text(encoding='utf-8-sig') if scenes_path else None
        p_fails, p_warns, p_counts = project_lint.validate_data(
            raw_registry, video_text=text, scene_text=scene_text, scoped=scoped
        )
        results['project_data'] = {
            'status': 'fail' if p_fails else 'pass',
            'fails': p_fails,
            'warns': p_warns,
            'counts': p_counts,
        }
        total_fails += len(p_fails)
        total_warns += len(p_warns)

    # 6. proofread_manifest (optional)
    if manifest_path:
        m_fails = manifest_lint.validate(prompt_path, manifest_path, require_shot_reviews)
        results['proofread_manifest'] = {
            'status': 'fail' if m_fails else 'pass',
            'require_shot_reviews': require_shot_reviews,
            'fails': m_fails,
            'warns': [],
        }
        total_fails += len(m_fails)

    return {
        'status': 'fail' if total_fails else 'pass',
        'file': str(prompt_path),
        'file_sha256': manifest_lint.digest(text),
        'total_fails': total_fails,
        'total_warns': total_warns,
        'checks': results,
        'boundary': '仅文本结构/预检/哈希检查，不证明语义、表演、真实绑定或成片视觉效果。',
    }


def format_report(report: dict) -> str:
    lines = [
        f"STATUS: {report['status'].upper()} | file={report['file']} | sha256={report['file_sha256'][:12]}...",
        f"SUMMARY: {report['total_fails']} FAIL, {report['total_warns']} WARN",
    ]
    for name, item in report['checks'].items():
        lines.append(f"  [{item['status'].upper()}] {name} (fails={len(item['fails'])}, warns={len(item['warns'])})")
        for err in item['fails']:
            lines.append(f"    FAIL: {err}")
        for warn in item['warns']:
            lines.append(f"    WARN: {warn}")
    lines.append(f"NOTE: {report['boundary']}")
    return '\n'.join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', required=True, type=Path, help='视频提示词文件')
    parser.add_argument('--model', default='seedance_2_5', help='模型ID（默认 seedance_2_5）')
    parser.add_argument('--duration', type=Decimal, help='单 Clip 预期时长（秒）')
    parser.add_argument('--dialogue-source', type=Path, help='同范围对白真值稿')
    parser.add_argument('--asset-registry', type=Path, help='项目 asset-registry.json')
    parser.add_argument('--scenes', type=Path, help='场景提示词文件（配合 --asset-registry）')
    parser.add_argument('--scoped', action='store_true', help='允许当前提示词文件仅覆盖总表的一部分（分批/抽样检查）')
    parser.add_argument('--rhythm-review', type=Path, help='节奏复核 JSON（启用严格校验）')
    parser.add_argument('--beat-plan', type=Path, help='节拍预算 JSON')
    parser.add_argument('--manifest', type=Path, help='校对覆盖清单 JSON')
    parser.add_argument('--require-shot-reviews', action='store_true', help='校对清单启用逐镜证据校验')
    parser.add_argument('--scaffold-manifest', type=Path, help='输出 SHA-256 绑定的 pending 校对清单骨架')
    parser.add_argument('--with-shot-reviews', action='store_true', help='骨架包含逐镜 shot_reviews 空白结构')
    parser.add_argument('--scaffold-rhythm', type=Path, help='输出 SHA-256 绑定的节奏复核空白骨架')
    parser.add_argument('--json', action='store_true', dest='as_json', help='以 JSON 格式输出总检报告')
    args = parser.parse_args()

    try:
        if args.duration is not None and (not args.duration.is_finite() or args.duration <= 0):
            raise ValueError('时长必须是有限正数')
        if args.scaffold_manifest:
            data = scaffold_manifest(args.file, with_shot_reviews=args.with_shot_reviews)
            args.scaffold_manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print(f'SCAFFOLDED manifest (pending): {args.scaffold_manifest}')
        if args.scaffold_rhythm:
            data = scaffold_rhythm_review(args.file)
            args.scaffold_rhythm.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print(f'SCAFFOLDED rhythm review (empty reasons): {args.scaffold_rhythm}')
        if args.scaffold_manifest or args.scaffold_rhythm:
            return 0
        report = run_all_checks(
            args.file,
            model=args.model,
            duration=args.duration,
            dialogue_source=args.dialogue_source,
            asset_registry=args.asset_registry,
            scenes_path=args.scenes,
            scoped=args.scoped,
            rhythm_review=args.rhythm_review,
            beat_plan=args.beat_plan,
            manifest_path=args.manifest,
            require_shot_reviews=args.require_shot_reviews,
        )
    except (OSError, UnicodeError, ValueError, InvalidOperation, json.JSONDecodeError) as exc:
        print(f'INPUT ERROR: {exc}', file=sys.stderr)
        return 2

    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_report(report))
    return 1 if report['total_fails'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
