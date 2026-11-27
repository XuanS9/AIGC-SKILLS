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
            segment('1', '5', '切至中景', 47, '固定',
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
                'view': {'evidence': '1s-5s｜切至中景｜视场角47°', 'assessment': '中景聚焦递钥匙与表情'},
                'trigger': {'evidence': '她把钥匙推到柜台中央后停住。', 'assessment': '主动交接动作清晰'},
                'performance': {'evidence': '眉心微收，嘴唇抿紧。', 'assessment': '两项面部线索可读'},
                'response': {'not_applicable': '单人镜头无同框听者'},
                'end_state': {'evidence': '钥匙停在柜台中央，她手收回。', 'assessment': '尾秒静止稳定可剪'},
                'readability': {'evidence': '她在画面左侧，右侧是窗', 'assessment': '中景脸手清晰无遮挡'},
                'timing': {'evidence': '1s-5s｜切至中景｜视场角47°', 'assessment': '4秒承载动作与尾秒停顿'},
                'decision': '保留该中景，完成递交与余韵。',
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

    def test_procedural_filler_warning_is_cross_genre_without_false_positives(self):
        def make_8seg_filler(actions, audio_spec=None):
            segs = [
                segment('0', '1', '全景', 63, '固定',
                        picture='画面左侧是走廊门，右侧是窗，她在中央站定。',
                        camera='固定，平视。', action='全员站定等待。', expression='目光向前。', end_state=None),
            ] + [
                segment(str(1 + i * 3), str(1 + (i + 1) * 3 if i < 7 else 30),
                        '切至中景' if i % 2 == 0 else '切至近景', 47 if i % 2 == 0 else 29, '固定',
                        picture='前景是门框与桌面，中景是她与物件，背景是墙面。',
                        camera='固定，平视。',
                        action=act,
                        expression='眉毛微沉，呼吸平稳。',
                        end_state='末秒静定不动。' if i == 7 else None)
                for i, act in enumerate(actions)
            ]
            return fenced(prompt(segs, audio=audio_spec or audio(HM)), duration='30')

        # 1. Modern urban commute / office routine filler -> caught
        modern_actions = [
            '她走出走廊，按下电梯上行按键，盯着楼层数字跳跃。',
            '电梯门滑开，她迈步进入轿厢并刷卡点亮楼层按键。',
            '电梯停稳，她穿过前台大厅，在访客登记表上签字后刷卡推门。',
            '她走进茶水间，拧开保温壶依次倒水冲咖啡并端杯。',
            '她穿过工位走廊，拿出钥匙解锁办公室木门推门入内。',
            '她把文件夹打包整理装盒，逐页核对并在末页盖章签字。',
            '她拿起桌角抹布擦拭台面，重新摆好杯碟与文件夹。',
            '她合上笔记本关机，端起水杯走出办公室停在门外走廊。',
        ]
        modern_warns = contract.boundary_warnings(make_8seg_filler(modern_actions))
        self.assertTrue(any('流程注水风险待复核' in w for w in modern_warns), modern_warns)

        # 2. Sci-fi console / airlock routine filler -> caught
        scifi_actions = [
            '技师走近主控制台，开机并逐排核对舱压仪表读数。',
            '他转动左排红色阀门，按下校准开关等待指标回正。',
            '他在键盘输入权限密码并点击面板确认外舱对接顺序。',
            '气闸舱门缓缓开启，机械臂搬运密封补给箱沿滑轨推入。',
            '两名船员推车经过走廊，逐一检查装备卡扣与接口按钮。',
            '技师拉下制动拉杆关闭外舱门，重新校准面板仪表。',
            '他擦拭观测窗雾气，在清单面板点击完成并打印回执。',
            '所有指示灯转绿，技师关机离席，气闸内通道清场停定。',
        ]
        scifi_warns = contract.boundary_warnings(
            make_8seg_filler(scifi_actions, audio(HM, '12s-15s｜技师平静说：{Channel three locked.}'))
        )
        self.assertTrue(any('流程注水风险待复核' in w for w in scifi_warns), scifi_warns)

        # 3. Industrial / mechanical hauling filler -> caught
        mech_actions = ['工匠转动绞盘、拉动滑轮麻绳并推动插销沿着导轨落下落锁。'] * 8
        mech_warns = contract.boundary_warnings(make_8seg_filler(mech_actions))
        self.assertTrue(any('流程注水风险待复核' in w for w in mech_warns), mech_warns)

        # 4. Novel domain (gardening / pottery, ZERO routine keywords) low-density stalling -> caught via Signal B
        novel_actions = [
            '花匠提着铜壶蹲在花坛左角，给第一排月季根部浇上清水。',
            '他放下水壶拿起小铲，轻轻拨松泥土并扶正倾斜的木牌。',
            '他顺着青砖小径走向温室北侧，伸手触摸叶片上的水珠。',
            '他在陶盆旁修剪两片枯叶，把剪下的枝叶放进竹篮里。',
            '他提着竹篮绕过石桌，沿着花架慢慢查看每盆花苞。',
            '他坐回木凳拿起粗布擦汗，抬头望向玻璃顶棚飘过的云影。',
            '他起身把竹篮挂回墙钩，顺手拍掉袖口沾上的泥土碎屑。',
            '他站在温室木架前看着花盆，呼吸平稳，暮光斜照地面。',
        ]
        novel_warns = contract.boundary_warnings(make_8seg_filler(novel_actions))
        self.assertTrue(any('低密度拖沓结构' in w for w in novel_warns), novel_warns)

        # 5. Shortened crisp clip (16s, 4 story segments) -> 0 warnings
        short_segs = [
            segment('0', '1', '全景', 63, '固定',
                    picture='画面左侧是电梯门，右侧是前台，她在中央。',
                    camera='固定，平视。', action='她站定。', expression='目光向前。', end_state=None),
        ] + [
            segment(str(1 + i * 3), str(4 + i * 3 if i < 3 else 16), '切至近景', 29, '固定',
                    picture='前景是门禁刷卡器，中景是她，背景是走廊。',
                    camera='固定，平视。', action=modern_actions[i], expression='神情沉静。',
                    end_state='她停在门前。' if i == 3 else None)
            for i in range(4)
        ]
        short_clip = fenced(prompt(short_segs, audio=audio(HM)), duration='16')
        self.assertFalse(any('流程注水风险待复核' in w for w in contract.boundary_warnings(short_clip)))

        # 6. Merged high-density dramatic clip (brief routine + confrontation with 5 dialogues) -> 0 warns
        merged_segs = [
            segment('0', '1', '全景', 63, '固定',
                    picture='画面左侧是办公室门，右侧是会议桌，她在中央站定。',
                    camera='固定，平视。', action='她站在桌旁等待。', expression='目光停在文件。', end_state=None),
            segment('1', '5', '切至特写', 29, '固定',
                    picture='前景是门锁，中景是撞开的木门，背景是走廊。',
                    camera='固定。', action='保镖撞开办公室门闯入，她抓起桌上证据喊住对方。', expression='眉紧锁，眼瞪大。', end_state=None),
            segment('5', '9', '切至中景', 47, '固定',
                    picture='前景是办公桌，中景是两人对峙，背景是落地窗。',
                    camera='固定。', action='对手反手落锁逼问她交出底牌，她冷眼拒绝。', expression='眼神冷盯，下颌紧收。', end_state=None),
        ] + [
            segment(str(9 + i * 3), str(12 + i * 3 if i < 5 else 30), '切至近景', 29, '固定',
                    picture='前景是合同，中景是对手，背景是夜窗。',
                    camera='固定。',
                    action='对手翻开合同摊牌威胁，她揭穿背叛条件并当场拒绝。',
                    expression='眼角冷眯，嘴角绷紧。',
                    end_state='合同摔落桌面，末秒静止不动。' if i == 5 else None)
            for i in range(6)
        ]
        dial_audio = audio(
            HM,
            '1s-4s｜她急喊：{Drop the lock!}',
            '5s-8s｜对手喝问：{Hand over the file!}',
            '12s-16s｜她冷声说：{Half now.}',
            '17s-21s｜对手追问：{You signed it already.}',
            '22s-26s｜她冷笑拒绝：{Not a word.}',
        )
        merged_clip = fenced(prompt(merged_segs, audio=dial_audio), duration='30')
        self.assertFalse(any('流程注水风险待复核' in w for w in contract.boundary_warnings(merged_clip)))

        # 7. Silent emotional drama clip -> 0 false positives
        emo_segs = [
            segment('0', '1', '全景', 63, '固定',
                    picture='画面左侧是伤者，右侧是海浪，她在中央跪坐。',
                    camera='固定，平视。', action='她跪在湿石旁。', expression='眼神落在伤肩。', end_state=None),
        ] + [
            segment(str(1 + i * 3), str(1 + (i + 1) * 3 if i < 7 else 30), '切至近景', 29, '固定',
                    picture='前景是她的手，中景是她的脸，背景是潮湿洞壁。',
                    camera='固定，平视。',
                    action='她凝视暗沉伤口，泪水滚过脸颊，强撑呼吸压住自责哭声。',
                    expression='眼眶泛红，嘴唇颤抖。',
                    end_state='末秒静止停稳。' if i == 7 else None)
            for i in range(8)
        ]
        emo_clip = fenced(prompt(emo_segs, audio=audio(HM)), duration='30')
        self.assertFalse(any('流程注水风险待复核' in w for w in contract.boundary_warnings(emo_clip)))

        # 8. Silent pure action chase clip -> 0 false positives
        action_segs = [
            segment('0', '1', '全景', 63, '固定',
                    picture='画面左侧是雨夜天台，右侧是铁梯，他在中央伏低。',
                    camera='固定，平视。', action='他蹲在天台边缘。', expression='眼神紧盯巷口。', end_state=None),
        ] + [
            segment(str(1 + i * 3), str(1 + (i + 1) * 3 if i < 7 else 30), '切至中景', 35, '固定',
                    picture='前景是雨帘水箱，中景是飞奔剪影，背景是警灯红蓝光。',
                    camera='固定，低位。',
                    action='他在湿滑屋檐间飞跃躲避身后追兵射击，翻身撞碎木箱阻路逃脱。',
                    expression='咬紧牙关，急速喘息。',
                    end_state='他跃入暗巷阴影停稳。' if i == 7 else None)
            for i in range(8)
        ]
        action_clip = fenced(prompt(action_segs, audio=audio(HM)), duration='30')
        self.assertFalse(any('流程注水风险待复核' in w for w in contract.boundary_warnings(action_clip)))

    def test_line_a_standalone_and_asset_basis_unified_runner(self):
        script = ROOT / 'scripts/studio_check.py'
        run = lambda *args: subprocess.run(
            [sys.executable, str(script), *args], capture_output=True, text=True
        )
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            scenes = d / 'scenes.md'
            scenes.write_text(
                '# 海崖巨城（海崖巨城@海崖巨城）\n\n```text\n'
                '广角低机位仰拍圣殿广场，门廊几盏壁灯在湿石铺出暖光。纯环境空场底图，无人物、无文字。\n```\n',
                encoding='utf-8',
            )
            chars = d / 'chars.md'
            chars.write_text(
                '# 阿岚（阿岚@阿岚）\n\n```text\n外形高辨识度，椭圆脸、颧骨清楚、下颌柔和。\n```\n',
                encoding='utf-8',
            )

            res = run('--scenes', str(scenes), '--characters', str(chars), '--json')
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            out = json.loads(res.stdout)
            self.assertEqual(out['status'], 'pass')
            self.assertIn('scene_prompts', out['checks'])
            self.assertIn('character_prompts', out['checks'])
            self.assertNotIn('director_contract', out['checks'])
            self.assertTrue(out['file_sha256'])
            self.assertTrue(any('scene-visible-fixture-leak' in w for w in out['checks']['scene_prompts']['warns']))
            self.assertTrue(any('char-abstract-label-dump' in w for w in out['checks']['character_prompts']['warns']))

            res_txt = run('--scenes', str(scenes), '--characters', str(chars))
            self.assertEqual(res_txt.returncode, 0, res_txt.stderr + res_txt.stdout)
            self.assertIn('[PASS] scene_prompts', res_txt.stdout)
            self.assertIn('[PASS] character_prompts', res_txt.stdout)

            bad_scenes = d / 'bad_scenes.md'
            bad_scenes.write_text(
                '# 雪原要塞（雪原要塞@雪原要塞）\n\n```text\n《示例片》质感的高山石堡。\n```\n',
                encoding='utf-8',
            )
            res_fail = run('--scenes', str(bad_scenes), '--json')
            self.assertEqual(res_fail.returncode, 1, res_fail.stderr + res_fail.stdout)
            out_fail = json.loads(res_fail.stdout)
            self.assertEqual(out_fail['status'], 'fail')
            self.assertEqual(out_fail['checks']['scene_prompts']['status'], 'fail')

            basis_md = d / 'new_scene.md'
            basis_md.write_text(
                '# 新场景（新场景@新场景）\n\n```text\n远景极低机位仰拍海崖黑石堡，冷灰雾切出锯齿大剪影。纯环境空场底图，无人物、无文字。\n```\n',
                encoding='utf-8',
            )
            reg = d / 'asset-registry.json'
            basis_fields = {
                k: {'text': f'依据：{k}', 'source': '剧本 1a'}
                for k in ('world', 'identity', 'traces', 'origin')
            }
            reg.write_text(json.dumps({
                'schema_version': 1,
                'assets': [{
                    'type': 'S',
                    'name': '新场景',
                    'handle': '@新场景',
                    'status': 'planned',
                    'file': None,
                    'prompt_file': 'new_scene.md',
                    'design_basis': basis_fields,
                    'script_features': [],
                }],
            }, ensure_ascii=False), encoding='utf-8')

            res_ab = run('--asset-registry', str(reg), '--asset-basis-only', '@新场景', '--json')
            self.assertEqual(res_ab.returncode, 0, res_ab.stderr + res_ab.stdout)
            out_ab = json.loads(res_ab.stdout)
            self.assertEqual(out_ab['status'], 'pass')
            self.assertEqual(out_ab['checks']['asset_basis']['status'], 'pass')
            self.assertNotIn('project_data', out_ab['checks'])

            # Invalid handle / missing target / scaffold without --file -> exit 2
            self.assertEqual(run('--asset-registry', str(reg), '--asset-basis-only', '@不存在').returncode, 2)
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run('--scaffold-manifest', str(d / 'm.json')).returncode, 2)


if __name__ == '__main__':
    unittest.main()
