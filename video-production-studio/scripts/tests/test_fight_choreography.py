"""Regressions for realistic martial arts choreography, anti-morphing rules, and selective action routing."""
from decimal import Decimal
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import director_contract_lint as contract
import shot_rhythm_lint as rhythm
from studio_documents import ref, linked_names
from test_examples import full_prompts, preflight_failures


class FightChoreographyTests(unittest.TestCase):
    def test_selective_action_routing_avoids_loading_all_fight_docs_at_once(self):
        load_map = ref('load-map.md').read_text(encoding='utf-8')
        action_line = next(
            line for line in load_map.splitlines()
            if line.startswith('- 动作、打斗与追逐')
        )
        for token in (
            '按类型分流，不全包一起读',
            'fight-choreography.md',
            'template-melee-example.md',
            '不读奇幻范本',
            '不读写实武指与近战范本',
            '仅打斗审片验收或生成崩坏返修',
            '**证据：**',
        ):
            with self.subTest(load_map_token=token):
                self.assertIn(token, action_line)

        director = ref('fight-director.md').read_text(encoding='utf-8')
        self.assertIn('本页导航', director[:1200])
        self.assertIn('二选一', director)
        self.assertIn('fight-choreography.md', linked_names(director, ref('fight-director.md')))
        self.assertIn('template-melee-example.md', linked_names(director, ref('fight-director.md')))

        fantasy_ex = ref('template-action-example.md').read_text(encoding='utf-8')
        self.assertIn('template-melee-example.md', linked_names(fantasy_ex, ref('template-action-example.md')))

    def test_choreography_card_is_compact_and_covers_realistic_melee_and_anti_morphing(self):
        card_path = ref('fight-choreography.md')
        card = card_path.read_text(encoding='utf-8')
        self.assertLess(len(card.encode('utf-8')), 10000)
        self.assertLess(len((ROOT / 'SKILL.md').read_text(encoding='utf-8').encode('utf-8')), 6800)

        for concept in (
            '本页导航',
            '格斗力学四拍与招式编舞语言',
            '短刃 / 冷兵器近战',
            '张力锁死三态',
            '人兽写实近身搏杀',
            'AI 视频事前防穿模武指五律',
            '轮廓分离律',
            '单向矢量切分律',
            '硬接触锚点律',
            '体能与战损只增不减律',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, card)

        diag = ref('fight-diagnostics.md').read_text(encoding='utf-8')
        self.assertIn('fight-choreography.md', linked_names(diag, ref('fight-diagnostics.md')))
        self.assertIn('软兵器/锁链软化打结', diag)
        self.assertIn('人兽近战尺度漂移或接触悬空', diag)

    def test_realistic_melee_example_passes_contract_preflight_craft_and_rhythm_cleanly(self):
        prompts = full_prompts('template-melee-example.md')
        self.assertEqual(len(prompts), 1)
        body = prompts[0]
        self.assertEqual(contract.check_document(body, Decimal(20)), ([], 1))
        self.assertEqual(contract.boundary_warnings(body), [])
        self.assertEqual(contract.craft_warnings(body), [])
        self.assertEqual(contract.static_flat_warnings(body), [])
        self.assertEqual(preflight_failures(body), [])

        wrapped = f'# Clip 1-1｜浅滩短链卡颚与短刃破甲｜时长：20秒\n```text\n{body}```\n'
        r_errors, r_warns, _ = rhythm.validate(wrapped)
        self.assertEqual(r_errors, [])
        self.assertEqual(r_warns, [])


if __name__ == '__main__':
    unittest.main()
