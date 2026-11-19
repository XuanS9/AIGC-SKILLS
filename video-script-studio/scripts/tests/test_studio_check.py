"""Tests for studio_check.py unified preflight runner, safe scaffolding, and lint v2 upgrades."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import director_contract_lint as contract
import proofread_manifest as manifest_lint
import shot_rhythm_lint as rhythm_lint
import studio_check
from studio_fixtures import HM, KEY, audio, fenced, prompt, segment, with_dialogue


class LintCraftUpgradesTests(unittest.TestCase):
    def test_declared_chinese_dialogue_passes_while_english_rejects_cjk(self):
        zh_prompt = with_dialogue().replace('对白语言：英语。', '对白语言：中文。').replace('{Here you go.}', '{给你。}')
        self.assertEqual(contract.check_document(zh_prompt, Decimal(5), dialogue_source='她：「给你。」'), ([], 1))

        en_broken = with_dialogue().replace('{Here you go.}', '{给你。}')
        errors, _ = contract.check_document(en_broken)
        self.assertTrue(any('已声明英文对白' in e for e in errors), errors)

    def test_sequential_fixed_and_push_does_not_false_conflict(self):
        seq = prompt([
            segment('0', '3', '近景', 29, '推近',
                    picture='她在画面左侧，右侧是窗，背景是书架。',
                    camera='先固定0.5秒，再缓慢推近约15cm，最后1秒固定停住。',
                    action='她将钥匙推到指尖停住。',
                    expression='眼睑绷紧，嘴唇抿紧。',
                    end_state='最后1秒她站定不动。'),
        ], cut=False)
        warns = contract.craft_warnings(seq)
        self.assertFalse(any('一镜一个主运动' in w for w in warns), warns)

        fast_track = prompt([
            segment('0', '2', '中景', 47, '跟拍',
                    picture='前景木桩掠过画面左侧，中景她在中央奔跑，背景是暗林。',
                    camera='贴地低位同速跟拍2秒约4米。',
                    action='她踏碎浅水冲向出口。',
                    expression='眉心紧锁，张口急喘。',
                    end_state='她冲到石阶前。'),
        ], cut=False)
        warns = contract.craft_warnings(fast_track)
        self.assertFalse(any('建议至少' in w for w in warns), warns)

    def test_dense_negative_visual_bans_warn(self):
        bloated = prompt([
            segment('0', '3', '全景', 84, '固定',
                    picture='画面左侧是龙，右侧是人，背景是石墙。',
                    camera='固定，平视。',
                    action='巨龙低伏，伤处不出现插入体外露，不能把龙缩成马匹，不缩水，不从颈缝自己发光，绝不把脚踝冻住，不要把人推到镜头前放大。',
                    expression='目光沉静，呼吸平稳。',
                    end_state='巨龙低伏不动。'),
        ], cut=False)
        warns = contract.craft_warnings(bloated)
        self.assertTrue(any('否定视觉禁令' in w for w in warns), warns)

    def test_root_entry_has_healthy_byte_headroom(self):
        size = len((ROOT / 'SKILL.md').read_text(encoding='utf-8').encode('utf-8'))
        self.assertLess(size, 6800)


class StudioCheckRunnerTests(unittest.TestCase):
    def test_unified_runner_json_and_text_cli(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'batch.md'
            p.write_text(fenced(with_dialogue(), duration='5'), encoding='utf-8')
            cmd = [sys.executable, str(ROOT / 'scripts/studio_check.py'), '--file', str(p), '--json']
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            data = json.loads(res.stdout)
            self.assertEqual(data['status'], 'pass')
            self.assertEqual(data['total_fails'], 0)
            self.assertIn('director_contract', data['checks'])
            self.assertIn('seedance_preflight', data['checks'])
            self.assertIn('shot_rhythm', data['checks'])
            self.assertEqual(data['file_sha256'], manifest_lint.digest(p.read_text(encoding='utf-8')))

            # Verify non-empty seedance_lint findings format cleanly without AttributeError
            p_warn = Path(td) / 'warn.md'
            p_warn.write_text(
                fenced(with_dialogue().replace('她在柜台旁递还钥匙', '她在柜台旁向 Nike 递还钥匙'), duration='5'),
                encoding='utf-8',
            )
            res_w = subprocess.run(
                [sys.executable, str(ROOT / 'scripts/studio_check.py'), '--file', str(p_warn),
                 '--model', 'seedance_2_0', '--json'],
                capture_output=True, text=True,
            )
            self.assertEqual(res_w.returncode, 0, res_w.stderr + res_w.stdout)
            warn_data = json.loads(res_w.stdout)
            self.assertTrue(warn_data['checks']['seedance_preflight']['warns'])

    def test_scaffolds_never_forge_approval_and_pass_once_filled(self):
        long_clip = prompt([
            segment('0', '1', '全景', 84, '固定',
                    picture='柜台在画面中央，她在画面左侧，窗在右侧。',
                    camera='固定，平视。', action='她站定不动。', expression='目光落在桌面。', end_state=None),
            segment('1', '5', '切至近景', 29, '固定',
                    picture='她在画面左侧，右侧是窗，背景是书架。',
                    camera='固定，平视。', action='她把钥匙推到柜台中央后停住。',
                    expression='眉心微收，嘴唇抿紧。', end_state='钥匙停在柜台中央，她手收回。'),
        ])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'batch.md'
            m_path = Path(td) / 'manifest.json'
            r_path = Path(td) / 'rhythm.json'
            p.write_text(fenced(long_clip, duration='5'), encoding='utf-8')

            res = subprocess.run([
                sys.executable, str(ROOT / 'scripts/studio_check.py'),
                '--file', str(p),
                '--scaffold-manifest', str(m_path), '--with-shot-reviews',
                '--scaffold-rhythm', str(r_path),
            ], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

            # Raw skeletons MUST fail strict validation (never auto-approved).
            self.assertTrue(manifest_lint.validate(p, m_path, require_shot_reviews=True))
            r_errors, _, _ = rhythm_lint.validate(
                p.read_text(encoding='utf-8'),
                review=json.loads(r_path.read_text(encoding='utf-8')),
                strict_review=True,
            )
            self.assertTrue(r_errors)

            # Once filled with genuine evidence and reasons, unified runner passes!
            r_data = json.loads(r_path.read_text(encoding='utf-8'))
            self.assertEqual(len(r_data['shots']), 1)
            r_data['shots'][0].update({
                'watch_task': '完整观察她递出钥匙后的犹豫与收手反应，确保关系落点清晰',
                'timing_basis': '文字估算：推钥匙与收回动作自然耗时约2.5秒，留1.5秒停顿余韵',
                'cut_reason': '动作完成且尾秒稳定收住后结束本条Clip，为下一条反打留接点',
            })
            r_path.write_text(json.dumps(r_data, ensure_ascii=False, indent=2), encoding='utf-8')

            m_data = json.loads(m_path.read_text(encoding='utf-8'))
            c1 = m_data['reviews']['1-1']
            c1['status'] = 'reviewed'
            c1['summary'] = '逐镜核对定位秒与递钥匙近景，表现与可读性成立。'
            s1, s2 = c1['shot_reviews']
            s1.update({
                'status': 'reviewed',
                'view': {'evidence': '0s-1s｜全景｜视场角84°', 'assessment': '开场定位全景交代柜台与站位'},
                'trigger': {'not_applicable': '定位秒静态站位，无新刺激'},
                'performance': {'evidence': '她站定不动。', 'assessment': '定位秒保持静止符合边界隔离'},
                'response': {'not_applicable': '单人镜头无同框对手'},
                'end_state': {'evidence': '目光落在桌面。', 'assessment': '视线落点明确可接下一镜'},
                'readability': {'evidence': '柜台在画面中央，她在画面左侧', 'assessment': '全景清晰交代空间位置'},
                'timing': {'evidence': '0s-1s｜全景｜视场角84°', 'assessment': '1秒定位符合预算'},
                'decision': '保留定位秒，交代开场空间。',
            })
            s2.update({
                'status': 'reviewed',
                'view': {'evidence': '1s-5s｜切至近景｜视场角29°', 'assessment': '近景聚焦递钥匙与表情'},
                'trigger': {'evidence': '她把钥匙推到柜台中央后停住。', 'assessment': '主动交接动作清晰'},
                'performance': {'evidence': '眉心微收，嘴唇抿紧。', 'assessment': '两项面部线索可读'},
                'response': {'not_applicable': '单人镜头无同框听者'},
                'end_state': {'evidence': '钥匙停在柜台中央，她手收回。', 'assessment': '尾秒静止稳定可剪'},
                'readability': {'evidence': '她在画面左侧，右侧是窗', 'assessment': '近景脸手清晰无遮挡'},
                'timing': {'evidence': '1s-5s｜切至近景｜视场角29°', 'assessment': '4秒承载动作与尾秒停顿'},
                'decision': '保留该近景，完成递交与余韵。',
            })
            m_path.write_text(json.dumps(m_data, ensure_ascii=False, indent=2), encoding='utf-8')

            res2 = subprocess.run([
                sys.executable, str(ROOT / 'scripts/studio_check.py'),
                '--file', str(p),
                '--rhythm-review', str(r_path),
                '--manifest', str(m_path), '--require-shot-reviews',
                '--json',
            ], capture_output=True, text=True)
            self.assertEqual(res2.returncode, 0, res2.stderr + res2.stdout)
            out2 = json.loads(res2.stdout)
            self.assertEqual(out2['status'], 'pass')
            self.assertEqual(out2['checks']['shot_rhythm']['status'], 'pass')
            self.assertEqual(out2['checks']['proofread_manifest']['status'], 'pass')

    def test_run_checks_with_asset_registry(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'batch.md'
            reg = Path(td) / 'asset-registry.json'
            body = with_dialogue().replace('本段无参考资产。', '@Lin 对应 林。\n@Counter 对应 柜台。')
            p.write_text(fenced(body, duration='5'), encoding='utf-8')
            reg.write_text(json.dumps({
                'schema_version': 1,
                'assets': [
                    {'handle': '@Lin', 'name': '林', 'status': 'planned', 'file': None},
                    {'handle': '@Counter', 'name': '柜台', 'status': 'available', 'file': 'counter.png'},
                ],
                'video_delivery': {
                    'clips': [{'id': '1-1', 'duration_seconds': 5}],
                    'object_usage': [],
                },
            }, ensure_ascii=False), encoding='utf-8')

            res = subprocess.run([
                sys.executable, str(ROOT / 'scripts/studio_check.py'),
                '--file', str(p),
                '--asset-registry', str(reg),
                '--scoped',
                '--json',
            ], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            out = json.loads(res.stdout)
            self.assertEqual(out['status'], 'pass')
            self.assertEqual(out['checks']['seedance_preflight']['status'], 'pass')
            self.assertEqual(out['checks']['project_data']['status'], 'pass')
            warns = out['checks']['seedance_preflight']['warns']
            self.assertTrue(any('asset-not-ready' in w and '@Lin' in w for w in warns), warns)
            self.assertFalse(any('@Counter' in w for w in warns), warns)


if __name__ == '__main__':
    unittest.main()
