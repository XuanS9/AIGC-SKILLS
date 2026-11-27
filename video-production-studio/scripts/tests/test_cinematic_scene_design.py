"""Regressions for cinematic scene design rules, routing, and scene craft lint warnings."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts/tests'))
import asset_basis_lint as basis_lint
from studio_documents import linked_names, ref


def _scene_registry(prompt_file: str = 'scenes.md', handle: str = '@海崖巨城', name: str = '海崖巨城',
                    kind: str = 'S') -> dict:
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


class CinematicSceneDesignTests(unittest.TestCase):
    def test_cinematic_scene_design_is_routed_across_entry_asset_and_review(self):
        for rel in (
            'SKILL.md',
            'references/core/load-map.md',
            'references/asset/spatial-layout.md',
            'references/asset/asset-design-basis.md',
            'references/asset/template-story-driven-assets.md',
            'references/core/quick-single-clip.md',
            'references/core/sample-approval.md',
            'references/review/production-checks.md',
        ):
            path = ROOT / rel
            with self.subTest(file=rel):
                self.assertIn('cinematic-scene-design.md', linked_names(path.read_text(encoding='utf-8'), path))

        doc = ref('cinematic-scene-design.md').read_text(encoding='utf-8')
        for concept in (
            '双层分离铁律',
            '1 ＋ 2–3 ＋ 1/3 留白原则',
            '机位与地平线统治力',
            '纯环境固定尺度锚',
            '大几何优先，先体块后纹理',
            '前中远三层景深与空气透视',
            '大明暗剪影与光影雕塑',
            '防误杀红线',
            '锚定邻近建筑比例',
            '单侧边角压暗框景',
            '画外间接漫射回光 ≠ 可见灯具/灯点',
            '生图模型与提示词格式匹配',
            'Seedream 4.5',
            '格式 B',
            '平庸说明版',
            '电影级宏伟版',
            '场景交付前五问',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, doc)

        img_models = ROOT / 'references/platform/image-models.md'
        self.assertIn('cinematic-scene-design.md', linked_names(img_models.read_text(encoding='utf-8'), img_models))

        gold_quotes = re.findall(r'\*\*电影级[^*]+\*\*[^\n]*\n>\s*([^\n]+)', doc)
        self.assertEqual(len(gold_quotes), 2)
        for idx, quote in enumerate(gold_quotes, 1):
            with self.subTest(gold_example=idx):
                self.assertEqual(basis_lint.check_scene_prompt_craft(quote), [])

        for project_term in ('烬港', '被缚之日', 'Runa', 'Ember', 'Kari', '黑锚', '旧船屋', '十字架'):
            with self.subTest(project_term=project_term):
                self.assertNotIn(project_term, doc)

    def test_scene_craft_lint_warns_without_failing_and_ignores_clean_grand_scenes(self):
        cases = [
            (
                'scene-future-plot-leak',
                '广角远景黑石城墙。基准外墙完整，只有战斗中被撞开后才露出缺口，不提前燃烧。纯环境空场底图，无人物、无文字。',
            ),
            (
                'scene-dense-negatives',
                '海岸雪丘。水面不铺白，不放火堆，不出现雾气遮面，不能把建筑画小，不用暖光，不得加入木桥。纯环境空场底图，无人物、无文字。',
            ),
            (
                'scene-invisible-layout-dump',
                '深谷石阶。高处窄隙在主视线被雪脊遮住，内部狭长通道容单人屈肩通过。纯环境空场底图，无人物、无文字。',
            ),
            (
                'scene-flat-noun-stack',
                '暗色历史奇幻港口建筑群实拍照片。厚重雪层覆盖着港湾边缘低缓海岸斜坡，沿岸依次分布着石墙、基座、主堡、塔楼、扶壁、仓库与石拱桥，昏暗灰雾笼罩整片海面与风化石砖表面。纯环境空场底图，无人物、无文字。',
            ),
            (
                'scene-visible-fixture-leak',
                '广角低机位仰拍圣殿广场，门廊深处几盏壁灯在湿润石板铺出暖光，海崖高墙角落透出几星灯点。纯环境空场底图，无人物、无文字。',
            ),
        ]
        for expected_code, body in cases:
            with self.subTest(code=expected_code):
                prompt_md = f'# 海崖巨城（海崖巨城@海崖巨城）\n\n```text\n{body}\n```\n'
                with tempfile.TemporaryDirectory() as td:
                    (Path(td) / 'scenes.md').write_text(prompt_md, encoding='utf-8')
                    findings = basis_lint.check(_scene_registry(), Path(td))
                self.assertEqual([f for f in findings if f[0] == 'FAIL'], [])
                warns = [f[2] for f in findings if f[0] == 'WARN']
                self.assertTrue(any(expected_code in w for w in warns), warns)

        clean_variants = [
            (
                'far_vantage_breaks_flat_stack',
                '暗色历史奇幻港口实拍照片，超远景极低机位微仰拍，地平线压在下三分之一。厚重雪坡之上，沿岸石墙、基座、主堡、塔楼、扶壁、仓库与石拱桥构成单一海岸巨城剪影，冷灰雾气拉开前中远空间层次。纯环境空场底图，无人物、无文字。',
            ),
            (
                'negated_fixtures_clean',
                '广角低机位仰拍圣殿广场，整座广场无可见火苗或壁灯，仅画外间接漫射回光落在湿石面。纯环境空场底图，无人物、无文字。',
            ),
        ]
        for label, body in clean_variants:
            with self.subTest(clean=label):
                prompt_md = f'# 海崖巨城（海崖巨城@海崖巨城）\n\n```text\n{body}\n```\n'
                with tempfile.TemporaryDirectory() as td:
                    (Path(td) / 'scenes.md').write_text(prompt_md, encoding='utf-8')
                    self.assertEqual(basis_lint.check(_scene_registry(), Path(td)), [])

        grand_clean = (
            '真人暗色历史奇幻实拍摄影，超远景极低机位微仰拍，地平线压在下三分之一。'
            '前景岩脊压暗框景，中景大片起伏冰原留白，远景海崖巨城层叠扶壁与高耸尖顶耸立，'
            '密排细小箭窗与百级细阶反衬数十米体量；冷灰海雾背光切出硬朗锯齿大剪影。'
            '纯环境空场底图，无人物、生物或可移动道具，无文字、图号与水印。'
        )
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / 'scenes.md').write_text(
                f'# 海崖巨城（海崖巨城@海崖巨城）\n\n```text\n{grand_clean}\n```\n',
                encoding='utf-8',
            )
            findings = basis_lint.check(_scene_registry(), Path(td))
        self.assertEqual(findings, [])

    def test_scene_craft_warnings_do_not_apply_to_character_or_prop_assets(self):
        non_scene_body = (
            '不出现外伤，不能穿披风，不要加花纹，不用金属扣，不放腰带，只有战斗中才显露裂痕，主视线被衣领遮住。'
        )
        for kind in ('C', 'B', 'P'):
            with self.subTest(kind=kind):
                with tempfile.TemporaryDirectory() as td:
                    (Path(td) / 'assets.md').write_text(
                        f'# 示例对象（示例对象@示例对象）\n\n```text\n{non_scene_body}\n```\n',
                        encoding='utf-8',
                    )
                    findings = basis_lint.check(
                        _scene_registry(prompt_file='assets.md', handle='@示例对象', name='示例对象', kind=kind),
                        Path(td),
                    )
                self.assertEqual(findings, [])

    def test_standalone_scenes_and_characters_cli_on_asset_basis_lint(self):
        script = ROOT / 'scripts/asset_basis_lint.py'
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            clean_scene = d / 'clean_scenes.md'
            clean_scene.write_text(
                '# 场景总表\n说明文字无代码块。\n\n## 海崖巨城（海崖巨城@海崖巨城）\n\n```text\n'
                '真人暗色实拍，超远景极低机位仰拍，地平线压在下三分之一，冷灰雾气切出巨城剪影，湿石泛微弱画外漫射回光。纯环境空场底图，无人物、无文字。\n```\n',
                encoding='utf-8',
            )
            warn_scene = d / 'warn_scenes.md'
            warn_scene.write_text(
                '# 圣殿广场（圣殿广场@圣殿广场）\n\n```text\n'
                '广角全景，门廊几盏壁灯照亮湿润石板，墙根只有战斗中才露出缺口。纯环境空场底图，无人物、无文字。\n```\n',
                encoding='utf-8',
            )
            bad_anchor_scene = d / 'bad_scenes.md'
            bad_anchor_scene.write_text(
                '# 雪原要塞（雪原要塞@雪原要塞）\n\n```text\n《示例片》质感的高山石堡。\n```\n',
                encoding='utf-8',
            )
            warn_char = d / 'chars.md'
            warn_char.write_text(
                '# 阿岚（阿岚@阿岚）\n\n```text\n面部特写：椭圆脸，颧骨清楚，下颌柔和，外形高辨识度。\n```\n',
                encoding='utf-8',
            )

            run = lambda *args: subprocess.run(
                [sys.executable, str(script), *args], capture_output=True, text=True
            )
            self.assertEqual(run('--scenes', str(clean_scene)).returncode, 0)
            res_w = run('--scenes', str(warn_scene))
            self.assertEqual(res_w.returncode, 0, res_w.stderr + res_w.stdout)
            self.assertIn('scene-visible-fixture-leak', res_w.stdout)
            self.assertIn('scene-future-plot-leak', res_w.stdout)
            self.assertEqual(run('--scenes', str(bad_anchor_scene)).returncode, 1)

            res_c = run('--characters', str(warn_char))
            self.assertEqual(res_c.returncode, 0, res_c.stderr + res_c.stdout)
            self.assertIn('char-generic-face-laundry', res_c.stdout)
            self.assertIn('char-abstract-label-dump', res_c.stdout)

            # Input error cases -> exit 2
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run('--only', '@海崖巨城').returncode, 2)
            self.assertEqual(run('--scenes', str(d / 'missing.md')).returncode, 2)


if __name__ == '__main__':
    unittest.main()
