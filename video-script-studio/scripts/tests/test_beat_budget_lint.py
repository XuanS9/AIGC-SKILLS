from pathlib import Path
import copy, hashlib, json, subprocess, sys, tempfile, unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import beat_budget_lint as gate
from studio_documents import ref

PROMPT = '''# Clip 1-1｜门口空路｜时长：6秒
```text
[参考资产]
本段无参考资产。
[生成目标]
观察空路在一阵风后重新安静。
[具体情节]
0s-3s｜全景｜视场角63°
摄影：固定在石路侧面，门洞在左后，旗在右前，保持地面可见。
演出：风掀起右前旗角，旗尾向门洞方向偏转，石路仍然无人。
声音：<旗角轻响。>
→ 结束：旗尾偏向左后，石路空着。
3s-6s｜切至中景｜视场角47°
摄影：固定拍右前旗角与门框，保持两者距离。
演出：旗角回落，尾端轻摆后垂下，地面上只有旧脚印。
声音：<风声渐低。>
→ 结束：旗角垂下，地面没有新增脚印。
[视觉风格]
灰蓝石路，既有门灯只照右前旗缘，远层沉暗。
[镜头]
只在指定处切镜，镜头不会自行切换。
[声音]
本段无对白（设计）。
NO BGM。
[保持一致]
旗和门位置固定，无字幕、无水印。
```
'''


def fixture():
    return {
        'schema_version': 1, 'version': 'scene-v1', 'state': 'locked', 'scope': '空路示例文字预算',
        'scene_duration_seconds': 5, 'clip_scope': ['1-1'],
        'prompt_sha256': {'prompt.md': hashlib.sha256(PROMPT.encode()).hexdigest()},
        'beats': [
            dict(id='wind', edit_range=[0, 3], budget_seconds=3, change='静旗被风吹动', required=['旗角改变'], omit=['无额外手续'], parallel=['无其他行动线'], timing_basis='文字估算风起至旗转三秒'),
            dict(id='settle', edit_range=[3, 5], budget_seconds=2, change='旗回垂，路仍空', required=['旗回落'], omit=['无额外步骤'], parallel=['无其他线'], timing_basis='文字估算回落两秒')
        ],
        'shot_mapping': [
            dict(clip_id='1-1', shot_id=1, beat_id='wind', source_range=[0, 3], edit_range=[0, 3]),
            dict(clip_id='1-1', shot_id=2, beat_id='settle', source_range=[3, 5], edit_range=[3, 5])
        ],
        'excluded_source_ranges': [dict(clip_id='1-1', source_range=[5, 6], reason='末秒生成余量不使用')],
        'events': [dict(id='guard', lane='守路', story_range=[0, 5], depends_on=[]),
                   dict(id='brace', lane='支点', story_range=[0, 2], depends_on=[]),
                   dict(id='release', lane='解救', story_range=[2, 4], depends_on=['brace'])]
    }


class BeatBudgetTests(unittest.TestCase):
    def setUp(self):
        self.plan = fixture()
    def validate(self, text=PROMPT):
        return gate.validate({'prompt.md': text}, self.plan)
    def assertFails(self, fragment):
        errors, _ = self.validate()
        self.assertTrue(any(fragment in e for e in errors), errors)
    def test_valid_trimmed_source_does_not_expand_edit(self):
        errors, stats = self.validate()
        self.assertEqual(errors, []); self.assertEqual(stats['scene_seconds'], '5')
        self.assertEqual(gate.number(stats['generated_seconds']), 6); self.assertEqual(gate.number(stats['excluded_seconds']), 1)
    def test_full_source_without_trim(self):
        self.plan['scene_duration_seconds'] = 6
        self.plan['beats'][1].update(edit_range=[3, 6], budget_seconds=3)
        self.plan['shot_mapping'][1].update(source_range=[3, 6], edit_range=[3, 6])
        self.plan['excluded_source_ranges'] = []
        self.assertEqual(self.validate()[0], [])
    def test_unlocked_plan_is_not_compile_truth(self):
        self.plan['state'] = 'proposed'; self.assertFails('must be locked')
    def test_missing_version(self):
        self.plan['version'] = ''; self.assertFails('missing version')
    def test_hash_drift(self):
        errors, _ = self.validate(PROMPT.replace('灰蓝', '深灰'))
        self.assertTrue(any('hash drift' in e for e in errors))
    def test_missing_scoped_clip(self):
        self.plan['clip_scope'] = ['9-1']; self.assertFails('clip_scope missing')
    def test_duplicate_scope(self):
        self.plan['clip_scope'] = ['1-1', '1-1']; self.assertFails('unique list')
    def test_missing_mapping(self):
        self.plan['shot_mapping'].pop(); self.assertFails('coverage ends')
    def test_extra_mapping_double_counts_time(self):
        self.plan['shot_mapping'].append(copy.deepcopy(self.plan['shot_mapping'][0])); self.assertFails('gap/overlap')
    def test_source_overlap(self):
        self.plan['shot_mapping'][1]['source_range'] = [2, 4]; self.assertFails('outside actual shot')
    def test_edit_gap(self):
        self.plan['shot_mapping'][1]['edit_range'] = [4, 6]; self.assertFails('final edit: gap')
    def test_mapping_spills_into_other_beat(self):
        self.plan['shot_mapping'][0]['edit_range'] = [1, 4]; self.assertFails('spills beyond')
    def test_budget_changed_only_in_prompt_mapping(self):
        self.plan['shot_mapping'][1].update(source_range=[3, 6], edit_range=[3, 6])
        self.plan['excluded_source_ranges'] = []; self.assertFails('spills beyond')
    def test_budget_value_differs_from_locked_range(self):
        self.plan['beats'][0]['budget_seconds'] = 4; self.assertFails('differs from locked range')
    def test_beats_gap_even_with_edit_coverage(self):
        self.plan['beats'][1].update(edit_range=[4, 5], budget_seconds=1); self.assertFails('scene beats: gap')
    def test_duplicate_beat_id(self):
        self.plan['beats'][1]['id'] = 'wind'; self.assertFails('duplicate beat')
    def test_unknown_shot(self):
        self.plan['shot_mapping'][1]['shot_id'] = 99; self.assertFails('unknown clip/shot/beat')
    def test_unreported_source_handle(self):
        self.plan['excluded_source_ranges'] = []; self.assertFails('source 1-1: coverage ends')
    def test_excluded_range_cannot_overlap_used_range(self):
        self.plan['excluded_source_ranges'][0]['source_range'] = [4, 6]; self.assertFails('source 1-1: gap/overlap')
    def test_no_fake_speed_compression(self):
        self.plan['shot_mapping'][1]['source_range'] = [3, 6]; self.assertFails('source/edit duration differs')
    def test_parallel_story_events_are_not_summed_into_edit(self):
        self.assertEqual(self.validate()[0], [])
    def test_release_cannot_precede_brace_completion(self):
        self.plan['events'][2]['story_range'] = [1, 4]; self.assertFails('starts before dependency')
    def test_missing_dependency(self):
        self.plan['events'][2]['depends_on'] = ['missing']; self.assertFails('unknown dependency')
    def test_urgent_pressure_must_be_explicit(self):
        self.plan['beats'][0]['urgent'] = True; self.assertFails('requires pressure')
        self.plan['beats'][0]['pressure'] = '守路者临时挡住近兵，解救者只有短窗口'
        self.assertEqual(self.validate()[0], [])
    def test_omissions_not_empty_placeholder(self):
        self.plan['beats'][0]['omit'] = []; self.assertFails('omit must contain')
    def test_parallel_not_empty_placeholder(self):
        self.plan['beats'][0]['parallel'] = ['']; self.assertFails('parallel must contain')
    def test_nan_and_bool_times_rejected(self):
        for value in [float('nan'), True, -1]:
            with self.subTest(value=value):
                self.plan = fixture(); self.plan['scene_duration_seconds'] = value
                self.assertFails('invalid plan header')
    def test_one_real_shot_can_span_two_beats_without_double_count(self):
        self.plan['beats'] = [dict(self.plan['beats'][0], edit_range=[0, 2], budget_seconds=2),
                              dict(self.plan['beats'][1], edit_range=[2, 5], budget_seconds=3)]
        self.plan['shot_mapping'] = [dict(clip_id='1-1', shot_id=1, beat_id='wind', source_range=[0, 2], edit_range=[0, 2]),
                                     dict(clip_id='1-1', shot_id=1, beat_id='settle', source_range=[2, 3], edit_range=[2, 3]),
                                     dict(clip_id='1-1', shot_id=2, beat_id='settle', source_range=[3, 5], edit_range=[3, 5])]
        self.assertEqual(self.validate()[0], [])
    def test_cli_uses_actual_current_file_and_writes_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / 'prompt.md').write_text(PROMPT)
            (root / 'plan.json').write_text(json.dumps(self.plan, ensure_ascii=False))
            result = subprocess.run([sys.executable, str(ROOT/'scripts/beat_budget_lint.py'), '--plan', str(root/'plan.json'), '--report', str(root/'report.json')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
            report = json.loads((root/'report.json').read_text()); self.assertEqual(report['state'], 'passed_budget_arithmetic_only')


class BudgetRoutingConsistencyTests(unittest.TestCase):
    def test_all_affected_owners_reference_budget(self):
        for name in ['narrative-planning.md','director-compiler.md','fight-director.md','shot-rhythm.md','production-checks.md','shot-executability.md','load-map.md','sample-approval.md']:
            self.assertIn('beat-budget.md', ref(name).read_text(), name)
        self.assertIn('beat-budget.md', (ROOT/'SKILL.md').read_text())
    def test_active_defaults_do_not_restore_target_runtime_fill(self):
        patterns = ['默认尽量接近30秒', '30秒是上限，也是编组目标', '未指定时生成片段默认以模型单次上限', '短于约20秒的 Clip 要']
        for name in ['narrative-planning.md','director-compiler.md','fight-director.md','higgsfield-shotlist-director.md','sample-approval.md']:
            text = ref(name).read_text()
            for bad in patterns:self.assertNotIn(bad,text,name)
    def test_budget_example_is_structural_not_claim_of_real_rescue(self):
        text = (ROOT/'references/director/beat-budget.md').read_text()
        for phrase in ['不是“救母必须15秒”', '切镜的成片时间仍串行相加', '不能从成品倒填', '不从自然语言推断节拍', '未预演']:
            self.assertIn(phrase, text)

if __name__ == '__main__':
    unittest.main()
