"""Every prompt example in the docs is checked by the real linters.

These are behaviour tests: they run director_contract_lint and seedance_lint on
the examples users are told to copy, so an example that drifts from the
contract fails here instead of being taught. They do not judge visual quality.
"""
from decimal import Decimal
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import director_contract_lint as contract
import seedance_lint as preflight

from studio_documents import ref
SPECS = preflight.load_specs(ref('model-specs.json'))
FENCE = re.compile(r'```text\n(.*?)```', re.S)


def full_prompts(name):
    """Fenced studio prompts in a doc, excluding placeholder templates."""
    text = (ref(name)).read_text(encoding='utf-8')
    return [b for b in FENCE.findall(text)
            if '[生成目标]' in b and '[具体情节]' in b and '<' not in b.split('[具体情节]', 1)[1][:40]]


def clip_document(name):
    """Example docs with '## Clip N-N｜…' sections become one multi-clip document."""
    text = (ref(name)).read_text(encoding='utf-8')
    parts = re.findall(r'^## Clip (\d+-\d+)｜[^\n]*\n+```text\n(.*?)```', text, re.S | re.M)
    return ''.join(f'# Clip {n}｜例｜时长：30秒\n```text\n{body}```\n' for n, body in parts), len(parts)


# (doc, expected count of complete prompts, declared durations or None)
EXAMPLES = [
    ('template-general-director-2-5-examples.md', 3, [16, 16, 14]),
    ('template-full-performance-example.md', 1, [30]),
    ('template-melee-example.md', 1, [20]),
    ('spatial-layout.md', 2, [6, 6]),
    ('template-ensemble-reaction.md', 1, [10]),
]
MULTI_CLIP = [('template-action-example.md', 2)]


def preflight_failures(text, model='seedance_2_5'):
    filt, struct, _ = preflight.preflight_document(text, None, SPECS[model])
    return [f for f in filt + struct if f.severity in ('FAIL', 'WARN')]


class ExamplesPassBothLintersTests(unittest.TestCase):
    def test_single_clip_examples(self):
        for name, count, durations in EXAMPLES:
            prompts = full_prompts(name)
            self.assertEqual(len(prompts), count, name)
            for body, duration in zip(prompts, durations):
                with self.subTest(doc=name, start=body[:24]):
                    self.assertEqual(contract.check_document(body, Decimal(duration)), ([], 1))
                    self.assertEqual(contract.boundary_warnings(body), [])
                    self.assertEqual(preflight_failures(body), [])

    def test_multi_clip_examples(self):
        for name, count in MULTI_CLIP:
            with self.subTest(doc=name):
                text, found = clip_document(name)
                self.assertEqual(found, count)
                self.assertEqual(contract.check_document(text), ([], count))
                self.assertEqual(contract.boundary_warnings(text), [])
                self.assertEqual(preflight_failures(text), [])

    def test_examples_follow_the_entry_contract(self):
        """The three user rules, checked on every example rather than by phrase."""
        bodies = [b for n, c, _ in EXAMPLES for b in full_prompts(n)]
        bodies += re.findall(r'```text\n(.*?)```', clip_document(MULTI_CLIP[0][0])[0], re.S)
        for body in bodies:
            with self.subTest(start=body[:24]):
                blocks = {n: c for n, _, c in contract.split_blocks(body)}
                self.assertEqual(list(blocks)[0], '参考资产')
                handles = contract.HANDLE.findall(body)
                self.assertEqual(handles, contract.HANDLE.findall(blocks['参考资产']))
                for line in blocks['参考资产'].splitlines():
                    if line != '本段无参考资产。':
                        self.assertTrue(line.startswith('@'), line)
                self.assertEqual(len(handles), len(set(handles)))
                scene, audio = blocks['具体情节'], blocks['声音']
                segments = contract.split_segments(scene)
                self.assertTrue(segments[-1]['end_state'])
                self.assertTrue(all(s['end_state'] is None for s in segments[:-1]))
                # Dialogue follows Higgsfield: only in [声音], as timed lines.
                self.assertNotRegex(scene, r'(?m)^\s*对白\s*[:：]')
                self.assertEqual(contract.DIALOGUE.findall(body),
                                 [l['text'] for l in contract.audio_lines(audio)])
                # First second carries the positioning hm when people are present.
                people = int(re.search(r'只有\s*(\d+)\s*人', blocks['角色']).group(1))
                first = contract.split_segments(scene)[0]
                self.assertLessEqual(first['end'] - first['start'], Decimal('1.5'))
                hm = [l for l in contract.audio_lines(audio) if contract.HM.match(l['text'])]
                self.assertEqual(bool(hm), people > 0)
        # No length cap: the longest example is far past the old 1,800 limit and still passes.
        self.assertGreater(max(len(b) for b in bodies), 1800)

    def test_cli_accepts_examples_with_dialogue_truth(self):
        body = full_prompts('template-general-director-2-5-examples.md')[0]
        with tempfile.TemporaryDirectory() as folder:
            prompt, truth = Path(folder) / 'p.txt', Path(folder) / 't.txt'
            prompt.write_text(body, encoding='utf-8')
            truth.write_text('周远：「Keep it.」', encoding='utf-8')
            for script, extra in (('director_contract_lint.py', ['--dialogue-source', str(truth), '--duration', '16']),
                                  ('seedance_lint.py', ['--preflight', '--model', 'seedance_2_5'])):
                result = subprocess.run([sys.executable, str(ROOT / 'scripts' / script), '--file', str(prompt), *extra],
                                        capture_output=True, text=True)
                with self.subTest(script=script):
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rainforest_plan_matches_prompt_and_dialogue(self):
        name = 'template-full-performance-example.md'
        plan, body = FENCE.findall(ref(name).read_text(encoding='utf-8'))
        blocks = {name: text for name, _, text in contract.split_blocks(body)}
        segments = contract.split_segments(blocks['具体情节'])
        index = re.findall(r'^  (\d+(?:\.\d+)?)–(\d+(?:\.\d+)?)s｜', plan, re.M)
        self.assertEqual([(Decimal(start), Decimal(end)) for start, end in index],
                         [(s['start'], s['end']) for s in segments])
        daughter = re.search(r'^@(\S+) 对应 ', blocks['参考资产']).group(1)
        dialogue = [(daughter, 'Come a little closer.'), ('父亲', "I'm fine right here."),
                    (daughter, 'Eyes on me.'), (daughter, 'Give me your hand.')]
        truth = '\n'.join(f'{speaker}：「{line}」' for speaker, line in dialogue)
        self.assertEqual(contract.check_document(body, Decimal(30), truth), ([], 1))
        spoken = [line for line in contract.audio_lines(blocks['声音'])
                  if not contract.HM.match(line['text'])]
        self.assertEqual([line['text'] for line in spoken], [text for _, text in dialogue])
        for line, (speaker, _) in zip(spoken, dialogue):
            self.assertTrue(line['speaker'].startswith(speaker), line)
            self.assertTrue(any(s['start'] <= line['start'] < line['end'] <= s['end'] for s in segments), line)

    def test_ensemble_example_dialogue_and_craft(self):
        body = full_prompts('template-ensemble-reaction.md')[0]
        truth = '林岚：「Take it.」\n周远：「Keep it.」'
        self.assertEqual(contract.check_document(body, Decimal('10'), truth), ([], 1))
        self.assertEqual(contract.craft_warnings(body), [])
        # Word coverage is mechanical; reaction causality is reviewed in the doc.
        missing = body.replace('4.2s-5.2s｜周远摇头低声说：{Keep it.}\n', '')
        self.assertTrue(contract.check_document(missing, Decimal('10'), truth)[0])

    def test_example_mutations_are_rejected(self):
        body = full_prompts('template-general-director-2-5-examples.md')[0]
        for old, new in [
            ('[生成目标]', '[一句话概述]'),
            ('[保持一致]', '【全局补充】'),
            ('4s-7s｜', '5s-7s｜'),
            ('对白语言：英语。', ''),
            ('NO BGM。', '(无音乐)'),
            ('视场角47°', '视场角50°'),
            ('0s-1s｜周远轻声：{Hm.}\n', ''),
            ('8s-10s｜周远低声说：{Keep it.}\n', ''),
        ]:
            with self.subTest(old=old):
                self.assertTrue(contract.check_document(body.replace(old, new))[0])


if __name__ == '__main__':
    unittest.main()
