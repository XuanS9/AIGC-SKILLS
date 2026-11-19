"""Workflow structure/impact regressions. These tests do not execute filmmaking Skills."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from studio_documents import ROOT, SKILL_ENTRIES, DOCS
sys.path.insert(0, str(ROOT / 'scripts'))
import workflow_router as router

SPEC = json.loads((ROOT / 'workflow-spec.json').read_text(encoding='utf-8'))


class WorkflowRouterTests(unittest.TestCase):
    def test_bundle_spec_is_valid_and_covers_shared_files(self):
        self.assertEqual(router.validate_spec(SPEC, ROOT), [])
        self.assertEqual(len(SPEC['skills']), 5)
        self.assertEqual(len(SKILL_ENTRIES), 5)

    def test_full_plan_covers_all_seven_stages_in_order(self):
        plan = router.suggest(SPEC, 'full')
        self.assertEqual([s['id'] for s in plan['stages']],
                         ['intake', 'planning', 'assets', 'directing', 'compilation', 'review', 'delivery'])
        self.assertEqual(plan['mode'], 'continuous')
        self.assertTrue(all(s['status'] == 'planned-not-executed' for s in plan['stages']))

    def test_full_plan_exposes_batch_loop_and_return_edges(self):
        plan = router.suggest(SPEC, 'full')
        self.assertEqual(plan['batch_loop'], ['assets', 'directing', 'compilation'])
        pairs = {(e['from'], e['to']) for e in plan['return_edges']}
        for pair in [('directing', 'assets'), ('directing', 'planning'), ('compilation', 'directing'),
                     ('compilation', 'assets'), ('review', 'assets'), ('review', 'directing'),
                     ('review', 'compilation'), ('review', 'intake')]:
            self.assertIn(pair, pairs)

    def test_prompt_revision_keeps_only_relevant_loop_and_edges(self):
        plan = router.suggest(SPEC, 'revise', 'prompt', '1-2')
        self.assertEqual(plan['batch_loop'], ['compilation'])
        self.assertTrue(all(e['from'] in {'compilation', 'review', 'delivery'} for e in plan['return_edges']))

    def test_bad_batch_loop_and_forward_return_edges_are_rejected(self):
        for loop in (['assets', 'compilation'], ['planning', 'assets'], ['missing'], [], None):
            spec = copy.deepcopy(SPEC)
            spec['batch_loop'] = {'stages': loop} if loop is not None else None
            with self.subTest(loop=loop):
                self.assertTrue(router.validate_spec(spec))
        for edge in ({'from': 'assets', 'to': 'review', 'when': 'x'}, {'from': 'review', 'to': 'missing', 'when': 'x'},
                     {'from': 'review', 'to': 'assets', 'when': ' '}, 'bad'):
            spec = copy.deepcopy(SPEC)
            spec['return_edges'].append(edge)
            with self.subTest(edge=edge):
                self.assertTrue(router.validate_spec(spec))

    def test_appearance_review_does_not_restart_intake_or_planning(self):
        plan = router.suggest(SPEC, 'revise', 'appearance', 'C01')
        self.assertEqual([s['id'] for s in plan['stages']],
                         ['assets', 'directing', 'compilation', 'review', 'delivery'])
        self.assertTrue(all(s['status'] == 'pending-review-not-forced-rewrite' for s in plan['stages']))

    def test_prompt_fix_does_not_redesign_assets_or_directing(self):
        plan = router.suggest(SPEC, 'revise', 'prompt', '1-2')
        self.assertEqual([s['id'] for s in plan['stages']], ['compilation', 'review', 'delivery'])

    def test_runtime_revision_starts_from_budget_planning(self):
        plan = router.suggest(SPEC, 'revise', 'runtime', '场景1')
        self.assertEqual(plan['stages'][0]['id'], 'planning')
        self.assertIn('assets', [s['id'] for s in plan['stages']])

    def test_camera_dialogue_action_go_to_director_before_compilation(self):
        for change in ('camera', 'dialogue', 'action'):
            with self.subTest(change=change):
                stages = router.suggest(SPEC, 'revise', change, '1-2')['stages']
                self.assertEqual([s['id'] for s in stages], ['directing', 'compilation', 'review', 'delivery'])

    def test_generated_result_is_diagnosed_before_choosing_repair(self):
        plan = router.suggest(SPEC, 'revise', 'generated-result', '1-2')
        self.assertEqual([s['id'] for s in plan['stages']], ['review', 'delivery'])
        self.assertIn('stage_impact_requires_project_evidence', plan['limits'])

    def test_revision_requires_known_change_and_scope(self):
        for change, scope in [('unknown', '1-2'), ('prompt', ''), ('prompt', '  '), ('prompt', None)]:
            with self.subTest(change=change, scope=scope), self.assertRaises(ValueError):
                router.suggest(SPEC, 'revise', change, scope)
        with self.assertRaises(ValueError):
            router.affected_stages(SPEC, ['missing'])

    def test_cycle_and_unknown_dependencies_are_rejected(self):
        for deps in (['delivery'], ['missing'], ['intake', 'intake']):
            spec = copy.deepcopy(SPEC)
            spec['stages'][1]['depends_on'] = deps
            self.assertTrue(router.validate_spec(spec))

    def test_duplicate_stage_and_unknown_skill_are_rejected(self):
        spec = copy.deepcopy(SPEC)
        spec['stages'][2]['id'] = 'planning'
        self.assertTrue(router.validate_spec(spec))
        spec = copy.deepcopy(SPEC)
        spec['stages'][2]['skill'] = 'nonexistent'
        self.assertTrue(router.validate_spec(spec))

    def test_missing_entry_and_missing_reference_owner_are_rejected(self):
        spec = copy.deepcopy(SPEC)
        spec['skills']['video-asset-designer']['entry'] = 'missing/SKILL.md'
        self.assertTrue(router.validate_spec(spec, ROOT))
        spec = copy.deepcopy(SPEC)
        del spec['reference_owners']['references/asset/asset-registry.md']
        self.assertTrue(router.validate_spec(spec, ROOT))

    def test_reference_must_not_escape_bundle(self):
        spec = copy.deepcopy(SPEC)
        spec['reference_owners']['../00_首页.md'] = 'video-script-studio'
        self.assertTrue(router.validate_spec(spec, ROOT))

    def test_required_handoff_cannot_be_bypassed_by_valid_known_stage(self):
        spec = copy.deepcopy(SPEC)
        spec['stages'][4]['depends_on'] = ['intake']
        self.assertTrue(router.validate_spec(spec))
        spec = copy.deepcopy(SPEC)
        spec['stages'][2]['skill'] = 'seedance-prompt-compiler'
        self.assertTrue(router.validate_spec(spec))

    def test_missing_evidence_limits_and_bad_field_types_fail(self):
        for path, value in [('limits', []), ('stages', None), ('changes', {})]:
            spec = copy.deepcopy(SPEC)
            spec[path] = value
            self.assertTrue(router.validate_spec(spec))
        spec = copy.deepcopy(SPEC)
        spec['changes']['prompt'] = [{}]
        self.assertTrue(router.validate_spec(spec))
        spec = copy.deepcopy(SPEC)
        spec['stages'][2]['skill'] = []
        self.assertTrue(router.validate_spec(spec))

    def test_advice_does_not_mutate_spec(self):
        original = copy.deepcopy(SPEC)
        router.suggest(SPEC, 'full')
        router.suggest(SPEC, 'revise', 'appearance', 'C01')
        self.assertEqual(SPEC, original)

    def test_cli_full_check_and_revision_work_outside_bundle(self):
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / 'project.md'
            project.write_text('existing project: do not modify', encoding='utf-8')
            before = hashlib.sha256(project.read_bytes()).hexdigest()
            for args in (['--check'], ['--action', 'full'],
                         ['--action', 'revise', '--change', 'prompt', '--scope', '1-2']):
                result = subprocess.run([sys.executable, str(ROOT / 'scripts/workflow_router.py'), *args],
                                        cwd=td, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                self.assertIn('no_project_writes', data['limits'])
            self.assertEqual(hashlib.sha256(project.read_bytes()).hexdigest(), before)
            self.assertEqual(sorted(p.name for p in Path(td).iterdir()), ['project.md'])

    def test_cli_bad_scope_or_spec_fails_without_success_claim(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/workflow_router.py'),
                                 '--action', 'revise', '--change', 'prompt'], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stderr)['status'], 'fail')
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'invalid.json'
            path.write_text('{not json', encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/workflow_router.py'),
                                     '--check', '--spec', str(path)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stderr)['status'], 'fail')


class WorkflowDocumentTests(unittest.TestCase):
    def test_all_specialists_link_scope_handoff_authority_and_checks(self):
        for path in SKILL_ENTRIES[1:]:
            with self.subTest(skill=path.parent.name):
                text = path.read_text(encoding='utf-8')
                for target in ('../../SKILL.md', '../../references/core/studio-workflow.md',
                               '../../references/core/load-map.md', '../../references/review/production-checks.md'):
                    self.assertIn(target, text)
                self.assertLess(len(text.encode('utf-8')), 10000)

    def test_continuous_and_checkpoint_modes_do_not_forge_user_approval(self):
        text = (ROOT / 'references/core/sample-approval.md').read_text(encoding='utf-8')
        for rule in ('连续制作（完整制作默认）', '逐阶段确认（用户选择）',
                     '内部校准展开', '不可伪记“用户已确认”', '不静默改掉真实待确认项',
                     '付费生成', '暂停受影响范围'):
            self.assertIn(rule, text)
        registry = (ROOT / 'references/asset/asset-registry.md').read_text(encoding='utf-8')
        self.assertIn('`confirmed` 只代表真实用户确认', registry)
        self.assertIn('保持 `pending`', registry)

    def test_removed_unconditional_pause_rules_do_not_reappear(self):
        # Exact obsolete instructions, not generic words that remain valid in checkpoint mode.
        obsolete = ('交付后沿原流程等待继续', '当前场景的视频完整交付后等待用户继续下一批',
                    '视频完整交付后等待下一批', '展开一个阶段之前，先确认这个阶段的样本',
                    '不自动展开后续场景', '等用户确认风格、节奏与预期效果后展开完整方案')
        for path in DOCS:
            for rule in obsolete:
                with self.subTest(file=str(path.relative_to(ROOT)), rule=rule):
                    self.assertNotIn(rule, path.read_text(encoding='utf-8'))

    def test_handoff_and_revision_preserve_versions_and_seams(self):
        text = (ROOT / 'references/core/studio-workflow.md').read_text(encoding='utf-8')
        for rule in ('源剧本路径/版本', '不可改项与授权', '产物与依赖', '状态与证据',
                     '只给阶段上界', '先失效再修', '前后接缝', '只有需修才重写',
                     '不把旧版通过传播给新稿', '最后有效阶段'):
            self.assertIn(rule, text)

    def test_full_delivery_does_not_mean_generated_media(self):
        text = (ROOT / 'references/core/studio-workflow.md').read_text(encoding='utf-8')
        for rule in ('样本或第一批不得冒充全范围完成', '文字制作交付完成',
                     '不代表用户逐项确认', '更不代表已生成', '未生成，视觉未验收'):
            self.assertIn(rule, text)
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('未修改运行器配置', readme)
        self.assertIn('共享包依赖', readme)

    def test_all_existing_production_tools_remain_in_command_reference(self):
        text = (ROOT / 'references/review/production-checks.md').read_text(encoding='utf-8')
        for name in ('director_contract_lint.py', 'seedance_lint.py', 'shot_rhythm_lint.py',
                     'beat_budget_lint.py', 'project_data_lint.py', 'asset_basis_lint.py', 'proofread_manifest.py'):
            self.assertIn(f'python3 scripts/{name}', text)
            self.assertTrue((ROOT / 'scripts' / name).is_file())

    def test_video_format_has_single_specialist_contract_not_root_duplication(self):
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertNotIn('## 视频提示词契约', text)
        contract = (ROOT / 'references/compiler/video-prompt-contract.md').read_text(encoding='utf-8')
        for rule in ('[参考资产]', '[具体情节]', '摄影：', '演出：', '{Hm.}', 'NO BGM。', '## 默认值'):
            self.assertIn(rule, contract)
        self.assertEqual(SPEC['reference_owners']['references/compiler/video-prompt-contract.md'],
                         'seedance-prompt-compiler')
        self.assertEqual(SPEC['reference_owners']['references/compiler/template-general-director-2-5.md'],
                         'seedance-prompt-compiler')


if __name__ == '__main__':
    unittest.main()
