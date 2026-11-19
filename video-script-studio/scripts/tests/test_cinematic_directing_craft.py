"""Regressions for the cinematic directing craft upgrade (routing, example ceiling, boilerplate lint)."""
from decimal import Decimal
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import director_contract_lint as lint
from studio_fixtures import prompt, segment
from test_examples import full_prompts


class CinematicDirectingCraftTests(unittest.TestCase):
    def test_cinematic_craft_is_routed_and_owned_by_director(self):
        spec = json.loads((ROOT / 'workflow-spec.json').read_text(encoding='utf-8'))
        self.assertEqual(
            spec['reference_owners']['references/director/cinematic-directing-craft.md'],
            'video-shot-director',
        )
        for rel in (
            'skills/video-shot-director/SKILL.md',
            'references/director/directorial-shot-design.md',
            'references/core/load-map.md',
            'references/review/production-checks.md',
            'references/compiler/template-full-performance-example.md',
            'references/compiler/template-general-director-2-5.md',
        ):
            with self.subTest(file=rel):
                self.assertIn('cinematic-directing-craft.md', (ROOT / rel).read_text(encoding='utf-8'))

        craft = (ROOT / 'references/director/cinematic-directing-craft.md').read_text(encoding='utf-8')
        for concept in (
            '主创导演阐述', '视听母题', '名场面镜头', '权力调度弧',
            '反全固定惰性', 'J-Cut', 'L-Cut', '尺度极差切', '声音真空',
            '平庸合规版', '强导演版', '导演张力自问',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, craft)

    def test_director_entry_stays_lean_and_puts_treatment_before_adaptation(self):
        text = (ROOT / 'skills/video-shot-director/SKILL.md').read_text(encoding='utf-8')
        self.assertLess(len(text.encode('utf-8')), 10000)
        self.assertLess(text.index('主创导演阐述'), text.index('生成适配'))

    def test_full_performance_example_models_cinematic_camera_and_sound_craft(self):
        doc = (ROOT / 'references/compiler/template-full-performance-example.md').read_text(encoding='utf-8')
        self.assertIn('视听母题：', doc)
        self.assertIn('名场面：', doc)
        body = full_prompts('template-full-performance-example.md')[0]
        self.assertEqual(lint.check_document(body, Decimal(30)), ([], 1))
        self.assertEqual(lint.boundary_warnings(body), [])
        blocks = {n: c for n, _, c in lint.split_blocks(body)}
        segs = [s for s in lint.split_segments(blocks['具体情节']) if s['full']]
        moving_or_handheld = sum(
            1 for s in segs
            if lint.camera_kind(s['move'] + ' ' + ' '.join(s['fields'].get('摄影', [])))[0] not in (None, '固定')
        )
        self.assertGreaterEqual(moving_or_handheld, 6)

    def test_lint_warns_on_boilerplate_camera_and_sound_copy_paste(self):
        placeholder = prompt([
            segment(
                '0', '3', '全景', 84, '固定',
                picture='85mm全画幅等效视角，f/4，固定，近层为主体，后层保留动作所需通路与地标；焦点跟随本段主体。',
                camera='',
                action='她停在画面左侧柜台前。',
                expression='目光落向前方。',
                sound='<本段实际接触声、呼吸与所在空间的连续环境声。>',
                end_state='她站在柜台前不动。',
            ),
        ], cut=False)
        warnings = lint.craft_warnings(placeholder)
        self.assertTrue(any('泛化占位套话' in w for w in warnings), warnings)

        repeated_sound = '<风声吹过走廊、远方传来持续脚步与衣料摩擦声>'
        pasted = prompt([
            segment('0', '1', '全景', 84, '固定', picture='画面左侧是门，右侧是窗，她在中央。',
                    camera='固定，平视。', action='她站定。', expression='目光向前。',
                    sound=repeated_sound, end_state=None),
            segment('1', '3', '切至中景', 47, '固定', picture='前景是木桌，中景是她在画面左侧。',
                    camera='固定，平视。', action='她抬起右手。', expression='眉心收紧。',
                    sound=repeated_sound, end_state=None),
            segment('3', '5', '切至近景', 29, '固定', picture='画面右侧是墙，她在左侧近处。',
                    camera='固定，平视。', action='她停住脚步。', expression='眼睑绷紧，嘴唇抿住。',
                    sound=repeated_sound, end_state='她停在墙边不动。'),
        ])
        warnings = lint.craft_warnings(pasted)
        self.assertTrue(any('逐字复用相同声音套话' in w for w in warnings), warnings)


if __name__ == '__main__':
    unittest.main()
