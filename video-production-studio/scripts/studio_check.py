#!/usr/bin/env python3
"""Unified preflight runner and hash-bound review scaffolder for video-production-studio.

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
import re
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import asset_basis_lint as basis_lint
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


def scaffold_rhythm_review(prompt_path: Path, clip_ids: list[str] | None = None) -> dict:
    """Build a SHA-256-bound skeleton for shot_rhythm_lint (over-threshold shots & equal runs)."""
    text = prompt_path.read_text(encoding='utf-8-sig')
    _, _, shots = rhythm.validate(text, clip_ids=clip_ids)
    long_shots = [
        s for s in shots
        if Decimal(str(s['duration'])) > Decimal(str(s.get('review_threshold', rhythm.REVIEW_THRESHOLD)))
    ]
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
    payload: dict = {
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
    if clip_ids:
        payload['scope'] = list(clip_ids)
    return payload


CAST_ASSET_TYPES = {'C', 'B', 'CHARACTER', 'CREATURE', 'ANIMAL'}
NPC_EXEMPT_RE = re.compile(r'(?:纯环境/群演建立豁免|群演建立豁免|无主角豁免)\s*[:：]\s*\S+')
DECLARED_DUR_RE = re.compile(r'时长\s*[:：]\s*(\d+(?:\.\d+)?)\s*秒')
REF_HANDLE_RE = re.compile(r'@[^\s，,。：:（）()\[\]【】]+')


def check_protagonist_presence(text: str, raw_registry: dict) -> tuple[list[str], list[str]]:
    """Flag extended or consecutive NPC-only clips lacking any registered C/B cast."""
    cast_handles: set[str] = set()
    for asset in raw_registry.get('assets', []):
        if not isinstance(asset, dict):
            continue
        atype = str(asset.get('type') or '').strip().upper()
        handle = str(asset.get('handle') or '').strip()
        if atype in CAST_ASSET_TYPES and handle:
            cast_handles.add(handle if handle.startswith('@') else f'@{handle}')
    if not cast_handles:
        return [], []

    try:
        clips = contract.parse_clips(text)
    except ValueError:
        return [], []

    fails: list[str] = []
    warns: list[str] = []
    run_clips: list[str] = []
    run_dur = Decimal(0)

    def flush_run() -> None:
        nonlocal run_clips, run_dur
        if len(run_clips) >= 2 and run_dur >= Decimal(30):
            fails.append(
                f'连续主角空窗（群演注水拦截）{"、".join(run_clips)}：连续 {len(run_clips)} 条 Clip'
                f'（共 {run_dur:g} 秒）无任何已登记主角/核心生物入画，存在严重情绪断链与注水风险；'
                f'请合龙压缩或切入主角视角/反应（确属有意建立镜可在块外标“纯环境/群演建立豁免：<理由>”）'
            )
        run_clips = []
        run_dur = Decimal(0)

    for clip in clips:
        if NPC_EXEMPT_RE.search(clip.metadata):
            flush_run()
            continue
        blocks = {bname: content for bname, _, content in contract.split_blocks(clip.body)}
        ref_block = blocks.get('参考资产', '')
        ref_handles = set(REF_HANDLE_RE.findall(ref_block))
        if ref_handles & cast_handles:
            flush_run()
            continue

        dur = Decimal(0)
        scene_block = blocks.get('具体情节', '')
        segs = contract.split_segments(scene_block) if scene_block else []
        if segs:
            dur = max(Decimal(str(s['end'])) for s in segs)
        else:
            m = DECLARED_DUR_RE.search(clip.metadata)
            if m:
                dur = Decimal(m.group(1))

        if dur > Decimal(15):
            warns.append(
                f'主角空窗/群演占屏复核 {clip.name}：本条 {dur:g} 秒未引用任何已登记主角/核心生物资产，'
                f'请核查是否为观众此刻想看的内容，能否与邻条合龙或切入主角反应（确属有意建立镜可在块外标“纯环境/群演建立豁免：<理由>”）'
            )
        run_clips.append(clip.name)
        run_dur += dur

    flush_run()
    return fails, warns


def run_all_checks(
    prompt_path: Path | None = None,
    *,
    model: str = 'seedance_2_5',
    duration: Decimal | None = None,
    dialogue_source: Path | None = None,
    asset_registry: Path | None = None,
    scenes_path: Path | None = None,
    characters_path: Path | None = None,
    scoped: bool = False,
    rhythm_review: Path | None = None,
    beat_plan: Path | None = None,
    manifest_path: Path | None = None,
    require_shot_reviews: bool = False,
    check_asset_basis: bool = False,
    asset_basis_only: list[str] | None = None,
    project_root: Path | None = None,
) -> dict:
    """Run applicable studio linters and return a structured result dict."""
    if (check_asset_basis or asset_basis_only) and asset_registry is None:
        raise ValueError('--check-asset-basis / --asset-basis-only 必须配合 --asset-registry')
    if manifest_path is not None and prompt_path is None:
        raise ValueError('--manifest 需要配合 --file 视频提示词文件')
    if rhythm_review is not None and prompt_path is None:
        raise ValueError('--rhythm-review 需要配合 --file 视频提示词文件')
    if dialogue_source is not None and prompt_path is None:
        raise ValueError('--dialogue-source 需要配合 --file 视频提示词文件')

    primary = prompt_path or scenes_path or characters_path or asset_registry or beat_plan
    if primary is None:
        raise ValueError('至少提供 --file、--scenes、--characters、--beat-plan 或 --asset-registry --check-asset-basis 之一')

    text: str | None = prompt_path.read_text(encoding='utf-8-sig') if prompt_path is not None else None
    source_text = dialogue_source.read_text(encoding='utf-8-sig') if dialogue_source else None
    results: dict[str, dict] = {}
    total_fails = 0
    total_warns = 0

    if text is not None:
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
        spec = preflight.resolve_model(specs, model)
        if spec is None:
            raise ValueError(f'未知模型：{model}')
        registry_data = (
            preflight.load_asset_registry(asset_registry)
            if asset_registry else None
        )
        def format_finding(f) -> str:
            detail = f'{f.rule} ({f.hit})' if getattr(f, 'hit', '') else f.rule
            return f'{detail}: {f.fix}' if getattr(f, 'fix', '') else detail

        defaults = preflight.Settings(duration=duration) if duration is not None else None
        filt, struct, _ = preflight.preflight_document(text, defaults, spec, registry_data)
        s_fails = [format_finding(f) for f in filt + struct if f.severity == 'FAIL']
        s_warns = [format_finding(f) for f in filt + struct if f.severity == 'WARN']
        results['seedance_preflight'] = {
            'status': 'fail' if s_fails else 'pass',
            'model': spec['id'],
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
        plan_data = json.loads(beat_plan.read_text(encoding='utf-8-sig'))
        if not isinstance(plan_data, dict) or not isinstance(plan_data.get('prompt_sha256'), dict):
            raise ValueError('节拍预算 JSON 缺少有效的 prompt_sha256 映射')
        budget_docs = {
            name: (beat_plan.parent / name).read_text(encoding='utf-8-sig')
            for name in plan_data['prompt_sha256']
        }
        b_fails, b_stats = budget_lint.validate(budget_docs, plan_data)
        results['beat_budget'] = {
            'status': 'fail' if b_fails else 'pass',
            'fails': b_fails,
            'warns': [],
            'stats': b_stats,
        }
        total_fails += len(b_fails)

    # 5. project_data_lint + optional asset_basis_lint (when asset_registry supplied)
    if asset_registry:
        raw_registry = json.loads(asset_registry.read_text(encoding='utf-8-sig'))
        has_view_plan = any(
            isinstance(a, dict) and a.get('view_plan')
            for a in raw_registry.get('assets', [])
        )
        run_basis = bool(check_asset_basis or asset_basis_only)
        standalone_registry = (text is None and scenes_path is None and characters_path is None and not run_basis)
        if text is not None or standalone_registry or (scenes_path is not None and (has_view_plan or not run_basis)):
            preflight.load_asset_registry(asset_registry)
            scene_text = (
                scenes_path.read_text(encoding='utf-8-sig')
                if scenes_path and (has_view_plan or not run_basis)
                else None
            )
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

        if text is not None:
            pp_fails, pp_warns = check_protagonist_presence(text, raw_registry)
            results['protagonist_presence'] = {
                'status': 'fail' if pp_fails else 'pass',
                'fails': pp_fails,
                'warns': pp_warns,
            }
            total_fails += len(pp_fails)
            total_warns += len(pp_warns)

        if run_basis:
            if asset_basis_only:
                known = {
                    a.get(k)
                    for a in raw_registry.get('assets', [])
                    if isinstance(a, dict)
                    for k in ('handle', 'name')
                }
                unknown = [x for x in asset_basis_only if x not in known]
                if unknown:
                    raise ValueError(f'--asset-basis-only 未在总表中找到：{unknown}')
            ab_findings = basis_lint.check(
                raw_registry, project_root or asset_registry.parent, only=asset_basis_only
            )
            ab_fails = [f'{label}: {msg}' for sev, label, msg in ab_findings if sev == 'FAIL']
            ab_warns = [f'{label}: {msg}' for sev, label, msg in ab_findings if sev == 'WARN']
            results['asset_basis'] = {
                'status': 'fail' if ab_fails else 'pass',
                'only': asset_basis_only or [],
                'fails': ab_fails,
                'warns': ab_warns,
            }
            total_fails += len(ab_fails)
            total_warns += len(ab_warns)

    # 6. Line A standalone scene_prompts / character_prompts checks
    if scenes_path is not None:
        sp_text = scenes_path.read_text(encoding='utf-8-sig')
        sp_sections = basis_lint.extract_prompt_sections(sp_text, scenes_path.name)
        sp_findings = basis_lint.check_scenes_file(scenes_path)
        sp_fails = [f'{label}: {msg}' for sev, label, msg in sp_findings if sev == 'FAIL']
        sp_warns = [f'{label}: {msg}' for sev, label, msg in sp_findings if sev == 'WARN']
        results['scene_prompts'] = {
            'status': 'fail' if sp_fails else 'pass',
            'sections': len(sp_sections),
            'fails': sp_fails,
            'warns': sp_warns,
        }
        total_fails += len(sp_fails)
        total_warns += len(sp_warns)

    if characters_path is not None:
        cp_text = characters_path.read_text(encoding='utf-8-sig')
        cp_sections = basis_lint.extract_prompt_sections(cp_text, characters_path.name)
        cp_findings = basis_lint.check_characters_file(characters_path)
        cp_fails = [f'{label}: {msg}' for sev, label, msg in cp_findings if sev == 'FAIL']
        cp_warns = [f'{label}: {msg}' for sev, label, msg in cp_findings if sev == 'WARN']
        results['character_prompts'] = {
            'status': 'fail' if cp_fails else 'pass',
            'sections': len(cp_sections),
            'fails': cp_fails,
            'warns': cp_warns,
        }
        total_fails += len(cp_fails)
        total_warns += len(cp_warns)

    # 7. proofread_manifest (optional)
    if manifest_path:
        m_fails = manifest_lint.validate(prompt_path, manifest_path, require_shot_reviews)
        results['proofread_manifest'] = {
            'status': 'fail' if m_fails else 'pass',
            'require_shot_reviews': require_shot_reviews,
            'fails': m_fails,
            'warns': [],
        }
        total_fails += len(m_fails)

    primary_text = text if text is not None else primary.read_text(encoding='utf-8-sig')
    return {
        'status': 'fail' if total_fails else 'pass',
        'file': str(primary),
        'file_sha256': manifest_lint.digest(primary_text),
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
    parser.add_argument('--file', type=Path, help='视频提示词文件（产线 B；仅跑产线 A 时可省略）')
    parser.add_argument('--model', default='seedance_2_5', help='模型ID（默认 seedance_2_5）')
    parser.add_argument('--duration', type=Decimal, help='单 Clip 预期时长（秒）')
    parser.add_argument('--dialogue-source', type=Path, help='同范围对白真值稿')
    parser.add_argument('--asset-registry', type=Path, help='项目 asset-registry.json')
    parser.add_argument('--scenes', type=Path, help='场景提示词文件（支持独立场景工艺检查，配合 --asset-registry 同时跑总表校验）')
    parser.add_argument('--characters', type=Path, help='角色提示词文件（独立或联合运行片名锚定与辨识度工艺检查）')
    parser.add_argument('--check-asset-basis', action='store_true', help='配合 --asset-registry 运行资产设计依据检查')
    parser.add_argument('--asset-basis-only', action='append', metavar='HANDLE',
                        help='仅检查本轮新建/修改资产依据（可重复，自动启用资产依据检查）')
    parser.add_argument('--project-root', type=Path, help='资产 prompt_file 解析根目录（默认总表目录）')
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
        if (args.scaffold_manifest or args.scaffold_rhythm) and not args.file:
            raise ValueError('--scaffold-manifest / --scaffold-rhythm 需要配合 --file 视频提示词文件')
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
        if not any((
            args.file,
            args.scenes,
            args.characters,
            args.beat_plan,
            args.asset_registry,
        )):
            raise ValueError('至少提供 --file、--scenes、--characters、--beat-plan 或 --asset-registry 之一')
        report = run_all_checks(
            args.file,
            model=args.model,
            duration=args.duration,
            dialogue_source=args.dialogue_source,
            asset_registry=args.asset_registry,
            scenes_path=args.scenes,
            characters_path=args.characters,
            scoped=args.scoped,
            rhythm_review=args.rhythm_review,
            beat_plan=args.beat_plan,
            manifest_path=args.manifest,
            require_shot_reviews=args.require_shot_reviews,
            check_asset_basis=args.check_asset_basis,
            asset_basis_only=args.asset_basis_only,
            project_root=args.project_root,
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
