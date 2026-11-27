"""Regressions for iconic character design rules, routing, examples, and character craft lint warnings."""
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts/tests'))
import asset_basis_lint as basis_lint
from studio_documents import linked_names, ref


def _asset_registry(prompt_file: str = 'chars.md', handle: str = '@海拉', name: str = '海拉',
                    kind: str = 'C') -> dict:
    basis = {
        key: {'text': f'测试依据：{name}', 'source': '测试剧本 1a'}
        for key in basis_lint.REQUIRED[kind]
    }
    return {
        'schema_version': 1,
        'assets': [{
            'type': kind,
            'name': name,
            'handle': handle,
            'status': 'planned',
            'file': None,
            'prompt_file': prompt_file,
            'design_basis': basis,
            'script_features': [],
        }],
    }


class IconicCharacterDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        template = ref('template-character-asset-delivery.md').read_text(encoding='utf-8')
        code = re.search(
            r'```python\n(def validate_character_sheet\(text\):.*?)\n```',
            template,
            re.S,
        ).group(1)
        namespace = {}
        exec(compile(code, str(ref('template-character-asset-delivery.md')), 'exec'), namespace)
        cls.validate_character = staticmethod(namespace['validate_character_sheet'])

    def test_iconic_character_design_is_routed_across_entry_asset_and_review(self):
        for rel in (
            'SKILL.md',
            'references/core/load-map.md',
            'references/core/quick-single-clip.md',
            'references/core/sample-approval.md',
            'references/asset/asset-design-basis.md',
            'references/asset/template-character-asset-delivery.md',
            'references/asset/template-story-driven-assets.md',
            'references/review/production-checks.md',
        ):
            path = ROOT / rel
            with self.subTest(file=rel):
                self.assertIn('iconic-character-design.md', linked_names(path.read_text(encoding='utf-8'), path))

        doc = ref('iconic-character-design.md').read_text(encoding='utf-8')
        for concept in (
            '双层分离铁律',
            '三秒视觉外号',
            '防误杀红线',
            '破除“AI 平均脸”',
            '涂黑剪影测试',
            '60 / 30 / 10',
            '材质双反差',
            '群像错位矩阵',
            '权重金字塔',
            '该美美、该丑丑',
            '角色交付前五问',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, doc)

        for project_term in ('烬港', '被缚之日', 'Runa', 'Ember', 'Kari', '黑锚', '旧船屋', '十字架'):
            with self.subTest(project_term=project_term):
                self.assertNotIn(project_term, doc)

    def test_iconic_examples_pass_six_line_validator_and_clean_lint(self):
        doc = ref('iconic-character-design.md').read_text(encoding='utf-8')
        blocks = re.findall(r'```text\n(.*?)\n```', doc, re.S)
        self.assertEqual(len(blocks), 2)
        for idx, body in enumerate(blocks, 1):
            with self.subTest(example=idx):
                self.assertEqual(self.validate_character(body), [])
                prompt_md = f'# 海拉（海拉@海拉）\n\n```text\n{body}\n```\n'
                with tempfile.TemporaryDirectory() as td:
                    (Path(td) / 'chars.md').write_text(prompt_md, encoding='utf-8')
                    findings = basis_lint.check(_asset_registry(), Path(td))
                self.assertEqual(findings, [])

    def test_character_craft_lint_warns_without_failing_and_ignores_clean_characters(self):
        cases = [
            (
                'char-generic-face-laundry',
                '面部特写：椭圆脸，颧骨清楚，下颌柔和，鼻梁略高，鼻尖圆钝，下唇略丰满，表情中性。',
            ),
            (
                'char-abstract-label-dump',
                '三格全身：外形高辨识度，气场强大、充满故事感，身穿黑衣站立。',
            ),
            (
                'char-generic-body-only',
                '三格全身：身高175cm，身材匀称，身穿蓝布长衣和黑靴，双手空着。',
            ),
        ]
        for expected_code, body in cases:
            with self.subTest(code=expected_code):
                prompt_md = f'# 海拉（海拉@海拉）\n\n```text\n{body}\n```\n'
                with tempfile.TemporaryDirectory() as td:
                    (Path(td) / 'chars.md').write_text(prompt_md, encoding='utf-8')
                    findings = basis_lint.check(_asset_registry(), Path(td))
                self.assertEqual([f for f in findings if f[0] == 'FAIL'], [])
                warns = [f[2] for f in findings if f[0] == 'WARN']
                self.assertTrue(any(expected_code in w for w in warns), warns)

    def test_character_craft_warnings_do_not_apply_to_non_character_assets(self):
        body = '椭圆脸，颧骨清楚，下颌柔和，高辨识度，身材匀称。'
        for kind in ('B', 'P', 'S'):
            with self.subTest(kind=kind):
                with tempfile.TemporaryDirectory() as td:
                    (Path(td) / 'assets.md').write_text(
                        f'# 示例对象（示例对象@示例对象）\n\n```text\n{body}\n```\n',
                        encoding='utf-8',
                    )
                    findings = basis_lint.check(
                        _asset_registry(prompt_file='assets.md', handle='@示例对象', name='示例对象', kind=kind),
                        Path(td),
                    )
                self.assertEqual(findings, [])


if __name__ == '__main__':
    unittest.main()
