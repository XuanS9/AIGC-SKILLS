"""Regressions for quick single-clip mode, rule-card/reference-bank layering, and cleanup."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/tests'))
from studio_documents import DOCS, linked_names, ref
from test_consistency import HISTORY


class QuickModeAndLayeringTests(unittest.TestCase):
    def test_quick_single_clip_guide_size_routing_and_boundaries(self):
        quick = ref('quick-single-clip.md')
        text = quick.read_text(encoding='utf-8')
        self.assertLess(len(text), 3000)
        self.assertIn('studio_check.py', text)
        self.assertIn('未生成，视觉未验收', text)
        for entry in (ROOT / 'SKILL.md', ROOT / 'README.md', ref('load-map.md')):
            with self.subTest(entry=entry.name):
                self.assertIn('quick-single-clip.md', linked_names(entry.read_text(encoding='utf-8'), entry))
        self.assertLess(len((ROOT / 'SKILL.md').read_text(encoding='utf-8').encode('utf-8')), 6800)

    def test_large_docs_split_into_rule_cards_and_reference_banks(self):
        splits = [
            ('higgsfield-camera.md', 'higgsfield-camera-catalog.md', 8000),
            ('higgsfield-audio.md', 'higgsfield-audio-reference.md', 13000),
            ('director-compiler.md', 'seedance-2-0-reference.md', 18000),
            ('higgsfield-acting.md', 'higgsfield-acting-examples.md', 22500),
            ('template-general-director-2-5.md', 'template-general-director-2-5-examples.md', 19500),
            ('higgsfield-style.md', 'higgsfield-style-catalog.md', 8500),
            ('cinematic-directing-craft.md', 'cinematic-directing-craft-examples.md', 18000),
        ]
        for parent_name, child_name, max_chars in splits:
            with self.subTest(parent=parent_name, child=child_name):
                parent = ref(parent_name)
                child = ref(child_name)
                p_text = parent.read_text(encoding='utf-8')
                c_text = child.read_text(encoding='utf-8')
                self.assertLess(len(p_text), max_chars)
                self.assertIn(child_name, linked_names(p_text, parent))
                if child_name != 'seedance-2-0-reference.md':
                    self.assertIn(parent_name, linked_names(c_text, child))

    def test_refactor_remnants_and_snapshot_drift_cleaned(self):
        stale = ('video-script-studio', '各执行 Skill', '每个专业 Skill', '只有对白原句用英文')
        targets = [p for p in DOCS if p.name not in HISTORY] + sorted((ROOT / 'scripts').glob('*.py'))
        for path in targets:
            text = path.read_text(encoding='utf-8')
            for phrase in stale:
                with self.subTest(file=path.name, phrase=phrase):
                    self.assertNotIn(phrase, text)
        for path in sorted((ROOT / 'references/platform/seedance-2-5').glob('*.md')):
            with self.subTest(file=path.name):
                self.assertNotIn('2026-08-07', path.read_text(encoding='utf-8'))

    def test_phase2_consolidation_nav_headers_and_size_budgets(self):
        # 1. Seedance 2.0 consolidated into a single compact reference
        s20_files = sorted(p.name for p in (ROOT / 'references/platform/seedance-2-0').glob('*.md'))
        self.assertEqual(s20_files, ['seedance-2-0-reference.md'])
        # 2. Global axioms & upstream contract alignment in studio-workflow / project-workspace
        wf = ref('studio-workflow.md').read_text(encoding='utf-8')
        self.assertIn('## 全局边界公理', wf)
        self.assertIn('copyVersion', wf)
        self.assertIn('Setpiece Map', wf)
        self.assertIn('全集情绪波形', wf)
        self.assertIn('五维鲜活锚', wf)
        pw = ref('project-workspace.md').read_text(encoding='utf-8')
        self.assertIn('copyVersion', pw)
        self.assertIn('Setpiece Map', pw)
        self.assertIn('全集情绪波形', pw)
        self.assertIn('五维鲜活锚', pw)
        retake = ref('director-control-retake.md').read_text(encoding='utf-8')
        self.assertIn('实测看片高频返修速查', retake)
        self.assertIn('实图生成验收与总表回填规程', retake)
        # 3. High-frequency large docs have page-nav headers
        for name in ('production-checks.md', 'project-workspace.md', 'spatial-layout.md',
                     'asset-design-basis.md', 'higgsfield-facs.md', 'vocab.md'):
            with self.subTest(nav=name):
                self.assertIn('本页导航', ref(name).read_text(encoding='utf-8')[:1200])
        # 4. Trimmed core docs stay within compact size budgets (prevent bloat regression)
        budgets = {
            'director-compiler.md': 18500,
            'narrative-planning.md': 32000,
            'directorial-shot-design.md': 50000,
            'seedance-2-0-reference.md': 15000,
        }
        for name, max_bytes in budgets.items():
            with self.subTest(budget=name):
                size = len(ref(name).read_text(encoding='utf-8').encode('utf-8'))
                self.assertLessEqual(size, max_bytes, f'{name} grew to {size} bytes > {max_bytes}')


if __name__ == '__main__':
    unittest.main()
