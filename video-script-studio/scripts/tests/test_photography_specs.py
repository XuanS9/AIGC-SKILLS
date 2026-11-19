"""Photography defaults must survive compilation; no claim of optical simulation."""
from decimal import Decimal
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import director_contract_lint as contract
from test_examples import full_prompts, preflight_failures

TARGET = 'higgsfield-camera.md#摄影规格与可见结果'


class PhotographySpecificationTests(unittest.TestCase):
    def test_default_is_connected_from_skills_contract_template_and_review(self):
        for name in (
            'SKILL.md', 'skills/video-shot-director/SKILL.md',
            'skills/seedance-prompt-compiler/SKILL.md',
            'references/compiler/video-prompt-contract.md',
            'references/compiler/director-compiler.md',
            'references/compiler/template-general-director-2-5.md',
            'references/core/load-map.md',
            'references/director/directorial-shot-design.md',
            'references/director/narrative-planning.md',
            'references/review/production-checks.md',
            'references/platform/seedance-2-5/higgsfield-seedance-2-5.md',
        ):
            with self.subTest(file=name):
                self.assertIn(TARGET, (ROOT / name).read_text())

    def test_owner_keeps_parameters_results_scope_and_simulation_boundaries(self):
        text = (ROOT / 'references/director/higgsfield-camera.md').read_text()
        section = text.split('## 摄影规格与可见结果\n')[1].split('## 摄影与光学设计校对')[0]
        for rule in ('摄影规格＋可见结果', '每条独立提示词写一次',
                     '每个真实镜头的起始摄影行', '焦距及画幅/等效基准',
                     'f值或T值', '拍摄高度及角度', '参数必须伴随效果',
                     '同镜跨时间段', '非摄影化动画', '不编造原片型号',
                     '历史项目不追溯重写', '不是API器材设置', '不保证精确模拟'):
            with self.subTest(rule=rule):
                self.assertIn(rule, section)

    def test_current_copyable_examples_contain_specs_in_prompt_not_only_notes(self):
        for name in ('template-general-director-2-5.md', 'template-full-performance-example.md'):
            bodies = full_prompts(name)
            self.assertTrue(bodies)
            for i, body in enumerate(bodies, 1):
                with self.subTest(file=name, prompt=i):
                    blocks = {n: b for n, _, b in contract.split_blocks(body)}
                    self.assertIn('摄影基准：Sony VENICE 2', blocks['镜头'])
                    self.assertIn('全画幅', blocks['镜头'])
                    for line in blocks['具体情节'].splitlines():
                        if line.startswith('摄影：'):
                            self.assertRegex(line, r'\d+(?:\.\d+)?mm全画幅等效')
                            self.assertRegex(line, r'f/\d+(?:\.\d+)?')
                            self.assertRegex(line, r'摄影机.*(?:高度|同高|上方|距|贴近)')
                            self.assertRegex(line, r'清楚|清晰|可辨|柔化|焦点')
                    self.assertEqual(contract.check_document(body)[0], [])
                    self.assertEqual(preflight_failures(body), [])

    def test_active_rules_do_not_strip_millimeters_or_keep_specs_only_outside(self):
        obsolete = ('不向当前Seedance正文强塞型号、毫米与光圈',
                    '本表的毫米/光圈词汇服务于非 Seedance 平台',
                    '当前Seedance正文仍编译为视角、清晰范围和焦外效果',
                    '视场角度数仍然胜过毫米数',
                    '设备/焦距/光圈仅按需作为设计参考，再编译成可见结果')
        for path in (ROOT / 'references').rglob('*.md'):
            if 'seedance-2-0' in path.parts:
                continue  # upstream historical branch; studio overrides explicitly
            text = path.read_text()
            for old in obsolete:
                with self.subTest(file=str(path.relative_to(ROOT)), old=old):
                    self.assertNotIn(old, text)


if __name__ == '__main__':
    unittest.main()
