"""Regressions for the cinematic directing craft upgrade (routing, example ceiling, boilerplate lint)."""
from decimal import Decimal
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
        for rel in (
            'SKILL.md',
            'references/director/directorial-shot-design.md',
            'references/core/load-map.md',
            'references/review/production-checks.md',
            'references/compiler/template-full-performance-example.md',
            'references/compiler/template-general-director-2-5.md',
        ):
            with self.subTest(file=rel):
                self.assertIn('cinematic-directing-craft.md', (ROOT / rel).read_text(encoding='utf-8'))

        craft = (ROOT / 'references/director/cinematic-directing-craft.md').read_text(encoding='utf-8')
        examples = (ROOT / 'references/director/cinematic-directing-craft-examples.md').read_text(encoding='utf-8')
        for concept in (
            '戏剧含金量前置门禁', '反流程注水',
            '主创导演阐述', '视听母题', '关键画面与覆盖', '权力调度弧',
            '艺术性破格构图白名单', '奇观与史诗美学构图四件套',
            '反全固定惰性', '大幅运镜三段设计法', '前景视差', '变速节奏原型',
            '蓄势释放型', '压迫爆点型', '动势接力型', '反爬楼梯开场',
            'J-Cut', 'L-Cut', '尺度极差切', '声音真空', 'Eye-Trace',
            'cinematic-directing-craft-examples.md', '导演张力自问',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, craft)
        for concept in ('平庸合规版', '强导演版', '对照四'):
            with self.subTest(example_concept=concept):
                self.assertIn(concept, examples)

        entry = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        for phrase in ('戏剧含金量', '反流程注水', '流程注水', '源稿问题与执行新增', '授权剧本修订并回写版本'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, entry)
        # Story changes return to the source; execution still owns coverage and timing.
        self.assertIn('信息性定位，不要求同级安装', craft)
        self.assertIn('缺陷回源，不现场加戏', craft)
        self.assertIn('不设核心画面数量配额', craft)

    def test_anti_filler_rules_and_lint_avoid_single_show_plot_props(self):
        craft = (ROOT / 'references/director/cinematic-directing-craft.md').read_text(encoding='utf-8')
        lint_src = (ROOT / 'scripts/director_contract_lint.py').read_text(encoding='utf-8')
        for ep2_specific in ('算筹', '金箱', '移笼落锁', '卷纸盖印', '抓反抗、压令、轰然落锁', '推盆', '磨斧', '蜡饼', '印柄'):
            self.assertNotIn(ep2_specific, craft)
            self.assertNotIn(ep2_specific, lint_src)

    def test_director_entry_stays_lean_and_puts_treatment_before_adaptation(self):
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertLess(len(text.encode('utf-8')), 6800)
        self.assertLess(text.index('**叙事兑现与问题分流：**'), text.index('**视听执行阐述：**'))
        self.assertLess(text.index('**视听执行阐述：**'), text.index('**生成适配与编译：**'))

    def test_full_performance_example_models_cinematic_camera_and_sound_craft(self):
        doc = (ROOT / 'references/compiler/template-full-performance-example.md').read_text(encoding='utf-8')
        self.assertIn('调度与关键画面：', doc)
        self.assertIn('父亲挡在女儿与根台之间、原站位空出', doc)
        body = full_prompts('template-full-performance-example.md')[0]
        self.assertEqual(lint.check_document(body, Decimal(30)), ([], 1))
        self.assertEqual(lint.boundary_warnings(body), [])
        blocks = {n: c for n, _, c in lint.split_blocks(body)}
        segs = [s for s in lint.split_segments(blocks['具体情节']) if s['full']]
        shots = {s['start']: s for s in segs}
        camera_and_result = {
            1: ('横移', '灰绿粗弧'),
            12: ('后退', '跟拍'),
            20: ('固定', '保留两张侧脸和中央双手'),
            26: ('后拉', '三人与蛇头的轮廓'),
        }
        for start, (motion, result) in camera_and_result.items():
            with self.subTest(shot=start):
                camera = ' '.join(shots[start]['fields']['摄影'] + shots[start]['fields'].get('运镜', []))
                self.assertIn(motion, camera)
                self.assertIn(result, camera)
        self.assertIn('鳞擦过树皮', ' '.join(shots[6]['fields']['声音']))
        self.assertIn('23s远端传来与先前同质', ' '.join(shots[20]['fields']['声音']))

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

    def test_static_flat_warning_catches_lazy_eye_level_and_allows_angled_or_moving_craft(self):
        flat_5 = prompt([
            segment('0', '1', '全景', 84, '固定', picture='画面左侧是门，右侧是窗，她在中央。',
                    camera='固定，平视。', action='她站定。', expression='目光向前。', end_state=None),
            segment('1', '3', '切至中景', 47, '固定', picture='前景是木桌，中景是她，背景是墙。',
                    camera='固定，平视。', action='她抬起右手。', expression='眉心收紧。', end_state=None),
            segment('3', '5', '切至近景', 29, '固定', picture='画面右侧是墙，她在左侧近处。',
                    camera='固定，平视。', action='她停住脚步。', expression='眼睑绷紧，嘴唇抿紧。', end_state=None),
            segment('5', '7', '切至中近景', 47, '固定', picture='前景是椅背，她在中景右侧。',
                    camera='固定，平视。', action='她放下手臂。', expression='呼吸放浅。', end_state=None),
            segment('7', '9', '切至全景', 84, '固定', picture='画面左侧是门，她在中央不动。',
                    camera='固定，平视。', action='她转身望向门口。', expression='目光沉定。', end_state='她停在门前不动。'),
        ])
        self.assertTrue(any('反全固定平视惰性' in w for w in lint.static_flat_warnings(flat_5)))

        crafted = flat_5.replace(
            '固定，平视。', '固定，低机位仰拍。', 2
        ).replace(
            '前景是椅背，她在中景右侧。', '前景是椅背，她在中景右侧，用 2 秒缓慢后拉约 25 cm。', 1
        )
        self.assertEqual(lint.static_flat_warnings(crafted), [])

    def test_expanded_camera_moves_and_scaffold_respect_dynamic_thresholds(self):
        import tempfile
        import studio_check

        self.assertEqual(lint.camera_kind('用 6 秒向上拉升约 12 米')[0], '升降/揭示')
        self.assertEqual(lint.camera_kind('以 25 km/h 低位 FPV 穿行约 20 米')[0], '穿行/FPV')
        self.assertEqual(lint.camera_kind('急推至眼部特写，耗时 1 秒')[0], '急推/甩镜')
        self.assertEqual(lint.camera_kind('沿湿阶通道前导跟拍 4 秒约 10 米')[0], '横移/跟拍')
        self.assertEqual(lint.camera_kind('固定，平视，不推进；焦点跟随主体')[0], '固定')

        sweeping = prompt([
            segment('0', '1', '全景', 84, '固定', picture='画面左侧是城垛，右侧是火光，主角在中央。',
                    camera='固定，平视。', action='主角站定。', expression='目光向前。', end_state=None),
            segment('1', '7', '切至全景', 84, '拉升', picture='前景旗杆掠过画面左缘，中景城沿主角，背景巨塔展开。',
                    camera='低位仰拍开始，用 5 秒向上拉升约 12 米，最后 1 秒停住。',
                    action='主角跨上砖沿，远处巨塔推进。', expression='眼神冷峻。', end_state='末秒稳住不动。'),
        ])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'sweep.md'
            p.write_text('# Clip 1-1｜大拉升｜时长：7秒\n```text\n' + sweeping + '```\n', encoding='utf-8')
            skel = studio_check.scaffold_rhythm_review(p)
            self.assertEqual(skel['shots'], [])

    def test_standalone_motion_line_and_physical_measure_and_rack_focus_trigger(self):
        import shot_rhythm_lint as rhythm

        # 1. Duration-only motion disguised next to 35mm lens & 30cm height MUST be caught
        vague = prompt([
            segment('0', '1', '全景', 84, '固定', picture='画面左侧是黑岩，右侧是海口，她在中央。',
                    camera='固定，平视。', action='她站定不动。', expression='目光向前。', end_state=None),
            segment('1', '5.5', '切至低位跟拍全景', 63, '跟拍',
                    picture='35mm全画幅等效视角，f/4；摄影机贴雪面约30厘米微仰，前景碎雪擦边，后景黑岩掠过。',
                    camera='用4.5秒沿雪滩左侧同步横移跟拍迫降滑行。',
                    action='巨龙砸落雪滩，她滚进积雪撑停。', expression='眉心紧锁。', end_state=None),
            segment('5.5', '9.5', '切至中景', 47, '微手持',
                    picture='50mm全画幅等效视角，f/2.8；前景左侧是她，右侧是伤龙，焦点从膝与脸移向渗血粗杆。',
                    camera='极轻呼吸感微手持。',
                    action='她拖着伤膝挪到龙肩旁。', expression='下唇咬破，呼吸急促。', end_state='末秒停在龙肩旁，镜头停住。'),
        ])
        warns = lint.craft_warnings(vague)
        self.assertTrue(any('未写距离' in w for w in warns), warns)
        self.assertTrue(any('移焦/转焦未写触发动作或时间窗口' in w for w in warns), warns)
        _, r_warns, _ = rhythm.validate('# Clip 1-1｜迫降｜时长：9.5秒\n```text\n' + vague + '```\n')
        self.assertTrue(any('1-1/2：4.5秒；非3秒硬上限' in w for w in r_warns), r_warns)

        # 2. Standalone 运镜： line with physical displacement + timed rack focus passes cleanly
        clean_block = (
            '[参考资产]\n本段无参考资产。\n\n'
            '[角色]\n只有 1 人，不出现其他人：Runa。\n\n'
            '[场景]\n雪滩与黑岩峡口。场景只含参考所示内容，不增加家具或房间。\n\n'
            '[生成目标]\nRuna随蓝龙迫降雪滩后忍痛爬向伤肩。\n\n'
            '[具体情节]\n'
            '0s-1s｜全景｜视场角84°\n'
            '摄影：24mm全画幅等效视角，f/5.6深景深参考，贴雪面约40厘米微仰；前景左右黑岩壁，中景雪滩展开，远景双龙与位于画面中央面向滩口的Runa掠入峡口。\n'
            '运镜：固定，不推拉。\n'
            '演出：Runa紧伏蓝龙颈背不动，画面地形与站位到位。\n\n'
            '1s-5s｜切至低位跟拍中全景｜视场角63°\n'
            '摄影：35mm全画幅等效视角，f/4景深参考，贴雪面约25厘米极低位仰拍；前景碎雪与湿礁擦过画底，后景黑岩壁压顶倒掠，焦点锁巨龙前胸与Runa。\n'
            '运镜：从蓝龙斜前方迎面开始，用4秒以约35 km/h沿雪滩向滩内同步斜后退跟拍约14米，结束时构图落定于侧伏滩中的蓝龙与画左撑停的Runa。\n'
            '演出：蓝龙砸落雪滩拖出血槽，Runa滚进积雪两圈后双臂撑停。\n'
            '声音：<巨躯砸雪闷雷声与滚雪急喘>\n\n'
            '5s-8s｜切至中景｜视场角47°\n'
            '摄影：50mm全画幅等效视角，f/2.8浅景深参考，压低在Runa跪姿胸肩高度微俯；前景左侧是Runa，右侧是渗血粗木弩杆；前1.5秒焦点锁她的脸与伤膝，第6.5秒随她挪近用1秒平稳移焦至渗血粗杆。\n'
            '运镜：前1.5秒极轻微手持稳住，随后用1秒随她爬行沿地面前推约50厘米至中近景，最后0.5秒停稳不动。\n'
            '演出：Runa撑起又跪塌咬破下唇，拖着伤膝快速挪到蓝龙左肩旁。\n'
            '声音：<膝盖砸雪闷声与压抑痛吸气>\n'
            '→ 结束：最后一秒Runa停在蓝龙左肩旁，镜头停住。\n\n'
            '[视觉风格]\n写实暗冷色调，阴雾雪光。\n\n'
            '[镜头]\n摄影基准：ARRI Alexa Mini LF，全画幅，球面定焦镜头。各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。\n\n'
            '[声音]\n本段无对白（设计）。\n0s-1s｜Runa轻声：{Hm.}\n现场声为海风与雪滩闷响。NO BGM。\n\n'
            '[保持一致]\n只有 1 人，Runa在左、蓝龙在右。无字幕、无水印。\n'
        )
        self.assertEqual(lint.check_document(clean_block, Decimal(8)), ([], 1))
        self.assertEqual(lint.boundary_warnings(clean_block), [])
        errors, r_warns2, _ = rhythm.validate('# Clip 1-1｜迫降｜时长：8秒\n```text\n' + clean_block + '```\n', None, True)
        self.assertEqual(errors, [])
        self.assertEqual(r_warns2, [])

    def test_setpiece_tiering_four_beat_craft_and_hero_keyframe_routing(self):
        craft = (ROOT / 'references/director/cinematic-directing-craft.md').read_text(encoding='utf-8')
        for concept in (
            '名场面分层与四拍工艺', 'Setpiece Map', '常规推进场', 'S 级名场面',
            '蓄势与静音', '空间/体量炸开', '重击定格', '代价余韵',
            '全片光色峰值曲线', 'Hero Keyframe', '后期配乐与低频声设计预留点',
            '待绘 Hero Keyframe，视觉未验收',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, craft)

        anchor = 'cinematic-directing-craft.md#35-名场面分层与四拍工艺'
        for rel in (
            'references/director/narrative-planning.md',
            'references/director/directorial-shot-design.md',
            'references/core/load-map.md',
            'references/review/production-checks.md',
        ):
            with self.subTest(file=rel):
                self.assertIn(anchor, (ROOT / rel).read_text(encoding='utf-8'))

        template = (ROOT / 'references/compiler/template-general-director-2-5.md').read_text(encoding='utf-8')
        self.assertIn('四拍工艺与光色峰值', template)
        self.assertIn('Hero Keyframe建议', template)
        self.assertIn('后期配乐/静音预留点', template)

        planning = (ROOT / 'references/director/narrative-planning.md').read_text(encoding='utf-8')
        self.assertIn('S 级名场面独立拆出 5–10 秒 Hero Keyframe 高规格短 Clip', planning)

    def test_master_craft_micro_expression_ensemble_resonance_and_psychological_camera(self):
        craft = (ROOT / 'references/director/cinematic-directing-craft.md').read_text(encoding='utf-8')
        for concept in (
            '大师级克制摄影与心理运镜四法', '大特写当全片最昂贵的子弹', '赖着不走', '视觉押韵', '声画减法',
            '特写微表情、配角共鸣箱与情绪蓄压', '三拍折返法', '惯性面具', '裂缝渗出', '反向对抗',
            '情绪共鸣箱四法', '最不可能动容者', '替主角哭', '多米诺延迟传染', '立场错位微反应',
            '情绪烘托三段引擎', '压盖子阶段克制憋紧',
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, craft)

        anchor = 'cinematic-directing-craft.md#45-特写微表情配角共鸣箱与情绪蓄压'
        for rel in (
            'references/director/higgsfield-acting.md',
            'references/director/directorial-shot-design.md',
            'references/core/load-map.md',
            'references/review/production-checks.md',
        ):
            with self.subTest(file=rel):
                self.assertIn(anchor, (ROOT / rel).read_text(encoding='utf-8'))

    def test_lens_psychology_vocal_subtext_and_upgraded_gold_examples(self):
        cam = (ROOT / 'references/director/higgsfield-camera.md').read_text(encoding='utf-8')
        for phrase in ('焦段的情绪心理学', '贴脸广角近景', '深焦纵深同框', '长焦压缩偷窥', '移焦夺权'):
            with self.subTest(doc='camera', phrase=phrase):
                self.assertIn(phrase, cam)

        audio = (ROOT / 'references/director/higgsfield-audio.md').read_text(encoding='utf-8')
        for phrase in ('声腔心理细节与声意反差', '声意反差', '生理破绽', '气息先行'):
            with self.subTest(doc='audio', phrase=phrase):
                self.assertIn(phrase, audio)

        examples = (ROOT / 'references/director/cinematic-directing-craft-examples.md').read_text(encoding='utf-8')
        self.assertIn('对照五：大师级情绪核爆', examples)
        self.assertIn('28mm全画幅等效视角', examples)
        self.assertIn('深焦纵深中景', examples)

        rainforest = (ROOT / 'references/compiler/template-full-performance-example.md').read_text(encoding='utf-8')
        self.assertIn('运镜：', rainforest)
        self.assertIn('后期配乐预留', rainforest)
        self.assertIn('三拍微表情折返', rainforest)

        ensemble = (ROOT / 'references/director/template-ensemble-reaction.md').read_text(encoding='utf-8')
        self.assertIn('运镜：', ensemble)
        self.assertIn('三人深焦中景', ensemble)
        self.assertIn('0.5秒', ensemble)

    def test_low_density_lead_in_mid_clip_freeze_and_addressee_lock_guards(self):
        # 1. Long low-dialogue clip with >=7.5s non-turn lead-in + mid-clip motion freeze + non-human addressee ambiguity
        bad_clip = '\n'.join([
            '[参考资产]',
            '@猎人 对应 猎人。',
            '@水手 对应 水手。',
            '@雪狼Rex 对应 雪狼Rex。',
            '@海岸 对应 海岸。',
            '',
            '[角色]',
            '只有 2 人，不出现其他人：水手、猎人。',
            '',
            '[场景]',
            '外景雾海礁滩。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            '水手靠岸走向岩墙撞见雪狼后被猎人喝止。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；前景左侧礁石，中景水手立于船头，右侧岩墙。',
            '运镜：固定，不推拉。',
            '演出：水手站在船头面向右侧不动。',
            '',
            '1s-6.5s｜切至中全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；前景礁石，中景水手靠岸走向右侧岩墙。',
            '运镜：用4.5秒向右平稳侧跟约4米，第5.5秒至6.5秒稳停。',
            '演出：水手跳下船头，整理水囊，沿碎石朝右侧岩墙走去。',
            '',
            '6.5s-10.5s｜切至中近景｜视场角47°',
            '摄影：50mm全画幅等效视角，f/2.8；前景左侧水手肩头，右侧潮湿岩角。',
            '运镜：用3秒跟行约1.8米，第9.5秒至10.5秒稳停。',
            '演出：水手贴着岩壁继续迈步停在转角边。',
            '',
            '10.5s-18s｜切至极低仰拍全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；前景左下水手背影，中景巨大雪狼Rex低吼扑前。',
            '运镜：用5秒沿地面缓慢前推约60厘米，第16秒至18秒稳住。',
            '演出：雪狼Rex撑身低吼露出獠牙扑向水手，水手摔倒在地。',
            '',
            '18s-26s｜切至中全景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/5.6；前景左下是倒地的水手，中景中央是持杖指着水手的猎人，右侧是低吼的雪狼Rex。',
            '运镜：固定，不推拉。',
            '演出：猎人冲出挡在水手与雪狼Rex之间，压低眉峰短喝止住巨狼，最后一秒定格不动。',
            '→ 结束：最后一秒猎人持杖站立，水手倒地，雪狼Rex停住，镜头静止。',
            '',
            '[视觉风格]',
            '写实暗冷影调。黄昏冷雾散射光。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。',
            '各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜水手轻声：{Hm.}',
            '22s-23.4s｜猎人压低声线喝道：{Rex. Down.}',
            '现场声为海风与狼吼。NO BGM。',
            '',
            '[保持一致]',
            '水手、猎人与雪狼Rex位置连贯。无字幕、无水印。',
        ])
        self.assertEqual(lint.check_document(bad_clip, Decimal(26)), ([], 1))
        warns = lint.boundary_warnings(bad_clip)
        self.assertTrue(any('低密度前摇风险' in w for w in warns), warns)
        self.assertTrue(any('片内中段动态镜后段提前稳停' in w for w in warns), warns)
        self.assertTrue(any('说话对象错位风险' in w and 'Rex' in w and '水手' in w for w in warns), warns)

        # 2. Fixed version: tight lead-in, continuous motion cuts, isolated speaker+creature two-shot -> zero warnings
        good_clip = '\n'.join([
            '[参考资产]',
            '@猎人 对应 猎人。',
            '@水手 对应 水手。',
            '@雪狼Rex 对应 雪狼Rex。',
            '@海岸 对应 海岸。',
            '',
            '[角色]',
            '只有 2 人，不出现其他人：水手、猎人。',
            '',
            '[场景]',
            '外景雾海礁滩。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            '水手绕角撞见雪狼Rex后摔倒，猎人切出面对面近景喝止雪狼并逼问水手。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；前景左侧礁石，中景水手立于船头，右侧岩墙。',
            '运镜：固定，不推拉。',
            '演出：水手站在船头面向右侧不动。',
            '',
            '1s-4.5s｜切至中景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/4；前景礁石，中景水手跳岸快步绕向右侧岩墙。',
            '运镜：用3.5秒以约6 km/h紧贴水手前推跟行约3米绕向岩角。',
            '演出：水手跳下船头快步绕过岩角，听见暗影低吼猛地急刹转头。',
            '',
            '4.5s-8.5s｜切至极低仰拍全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；前景左下水手连退甩开水囊，中景巨大雪狼Rex低吼扑前。',
            '运镜：用满4秒沿地面持续匀速前推约90厘米直逼雪狼巨躯。',
            '演出：雪狼Rex撑身低吼扑前，前景水手同拍暴退两步滑摔在地。',
            '',
            '8.5s-12s｜切至近景｜视场角47°',
            '摄影：50mm全画幅等效视角，f/2.8；画框内只收左侧正面向右的猎人与右侧贴脸的雪狼Rex巨首，背景黑岩虚化。',
            '运镜：固定，不推拉。',
            '演出：猎人正面直视右侧雪狼Rex竖瞳、掌心按住狼吻压低眉峰短促喝令，雪狼Rex喷气退半步。',
            '',
            '12s-19s｜切至中近景｜视场角47°',
            '摄影：50mm全画幅等效视角，f/2.8；前景右侧下方是倒地水手，左侧是转回俯盯他的猎人。',
            '运镜：前4秒固定逼问，第16秒至18秒缓推20厘米，第18秒至19秒稳停。',
            '演出：猎人转回俯盯倒地水手冷声审问其来历，水手咽沫后放低短刀举手不动。',
            '→ 结束：最后一秒水手放刀举手不动，猎人俯盯未退，镜头静止。',
            '',
            '[视觉风格]',
            '写实暗冷影调。黄昏冷雾散射光。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。',
            '各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜水手轻声：{Hm.}',
            '9s-10.4s｜猎人正面直视贴脸雪狼Rex、向巨狼喝道：{Rex. Down.}',
            '12.5s-17.5s｜猎人转回俯盯倒地水手冷硬审问道：{Drop the blade. Who sent you here?}',
            '现场声为海风与狼吼骤停。NO BGM。',
            '',
            '[保持一致]',
            '水手、猎人与雪狼Rex位置连贯。无字幕、无水印。',
        ])
        self.assertEqual(lint.check_document(good_clip, Decimal(19)), ([], 1))
        good_warns = lint.boundary_warnings(good_clip)
        self.assertFalse(any('低密度前摇风险' in w for w in good_warns), good_warns)
        self.assertFalse(any('片内中段动态镜后段提前稳停' in w for w in good_warns), good_warns)
        self.assertFalse(any('说话对象错位风险' in w for w in good_warns), good_warns)
        self.assertFalse(any('多人同框说话对象未锁定' in w for w in good_warns), good_warns)

    def test_talking_head_block_voice_in_sfx_low_shot_flat_and_red_team_routing(self):
        import shot_rhythm_lint as rhythm

        # 1. Routing check for independent red-team review
        self.assertIn('独立红队审片', (ROOT / 'SKILL.md').read_text(encoding='utf-8'))
        self.assertIn('独立红队审片（写审分离，取代自写自批）', (ROOT / 'references/review/production-checks.md').read_text(encoding='utf-8'))

        # 2. >8s static talking-head monologue is hard-blocked in shot_rhythm_lint (even with review JSON)
        #    AND voice-in-SFX is hard-blocked in director_contract_lint
        #    AND 19s clip with only 2 flat story shots is caught by static_flat_warnings
        lazy_talking_head = '\n'.join([
            '# Clip 1-1｜站桩干聊｜时长：19秒',
            '```text',
            '[参考资产]',
            '本段无参考资产。',
            '',
            '[角色]',
            '只有 2 人，不出现其他人：水手（身高172cm）、船长（身高178cm）。',
            '',
            '[场景]',
            '外景雾海礁滩。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            '水手向船长长段辩解。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长。',
            '运镜：固定，不推拉。',
            '演出：水手站在左侧面对船长不动。',
            '',
            '1s-14s｜切至中景｜视场角47°',
            '摄影：50mm全画幅等效视角，f/2.8；前景右侧是船长肩背，中景左侧是平视站立的水手，背景是礁石海雾。',
            '运镜：固定，不推拉。',
            '演出：水手举手急促辩解，紧盯右侧船长脸色。',
            '声音：<冷风声中干哑急促的男声辩解声>',
            '',
            '14s-19s｜切至近景｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；画面右侧是船长平视面对水手，左侧为海雾。',
            '运镜：固定，不推拉。',
            '演出：船长眉心收紧、嘴唇抿住冷声追问，停稳不动。',
            '声音：<冷海风声>',
            '→ 结束：最后一秒船长冷眼不动，镜头静止。',
            '',
            '[视觉风格]',
            '写实暗冷影调。铅灰雾光。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。',
            '各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜水手轻声：{Hm.}',
            '1.5s-13.5s｜水手急促辩解道：{Neither. My crew got impounded at the harbor and they sent me out before dawn tide for fresh water alone.}',
            '14.5s-17.5s｜船长冷声追问道：{What sails at dawn?}',
            '现场声为冷风与海浪。NO BGM。',
            '',
            '[保持一致]',
            '水手在左、船长在右。无字幕、无水印。',
            '```',
        ])
        c_fails, _ = lint.check_document(lazy_talking_head)
        self.assertTrue(any('混写了人声/对白描述' in e for e in c_fails), c_fails)
        self.assertTrue(any('反全固定平视惰性' in w for w in lint.static_flat_warnings(lazy_talking_head)))

        # Clean SFX so contract passes, verify shot_rhythm_lint STILL hard-blocks the 13s talking head
        clean_sfx = lazy_talking_head.replace('<冷风声中干哑急促的男声辩解声>', '<冷风掠过礁石声>')
        r_fails, _, _ = rhythm.validate(clean_sfx)
        self.assertTrue(any('超长站桩干聊拦截' in e for e in r_fails), r_fails)

    def test_silent_face_closeup_anti_freeze_hard_blocks_and_step_jump_guards(self):
        import shot_rhythm_lint as rhythm

        def make_clip(segs_text, audio_lines_text):
            return '\n'.join([
                '# Clip 1-1｜静脸防僵回归｜时长：12秒',
                '```text',
                '[参考资产]',
                '本段无参考资产。',
                '',
                '[角色]',
                '只有 2 人，不出现其他人：水手（身高172cm）、船长（身高178cm）。',
                '',
                '[场景]',
                '外景雾海礁滩。场景只含参考所示内容，不增加家具或房间。',
                '',
                '[生成目标]',
                '测试无开口人脸特写的防僵拦截与跨镜接力放行。',
                '',
                '[具体情节]',
                '0s-1s｜全景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长。',
                '运镜：固定，不推拉。',
                '演出：水手站在左侧面对船长不动。',
                '',
                segs_text,
                '',
                '[视觉风格]',
                '写实暗冷影调。铅灰雾光。',
                '',
                '[镜头]',
                '摄影基准：ARRI Alexa 65，16:9，Primo 70。',
                '各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
                '',
                '[声音]',
                '对白语言：英语。',
                '0s-1s｜水手轻声：{Hm.}',
                audio_lines_text,
                '现场声为冷风与海浪。NO BGM。',
                '',
                '[保持一致]',
                '水手在左、船长在右。无字幕、无水印。',
                '```',
            ])

        # 1. Extreme >6.0s pure static silent face close-up -> hard FAIL
        extreme_static = make_clip(
            '\n'.join([
                '1s-7.5s｜切至船长近景｜视场角29°',
                '摄影：85mm全画幅等效视角，f/2.8；画面右侧是船长面部近景，左侧海雾虚化，焦点锁双眼与唇线。',
                '运镜：固定，不推拉。',
                '演出：画外话音落耳，船长目光沉沉盯住左侧镜头外，双唇紧抿。',
                '',
                '7.5s-12s｜切至全景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长，后景黑岩。',
                '运镜：用3.5秒缓慢后拉约1米，最后1秒停稳。',
                '演出：水手后退半步，船长持桨站定。',
                '→ 结束：最后一秒两人停稳不动，镜头静止。',
            ]),
            '1.2s-7.0s｜画外水手低声说：{The barge sails at dawn.}',
        )
        fails_ext, _, _ = rhythm.validate(extreme_static)
        self.assertTrue(any('超长纯固定静脸拦截' in e for e in fails_ext), fails_ext)

        # 1b. 3.5s static silent face with weak diluters -> WARN (not hard-killed), catches weak wording
        weak_static = make_clip(
            '\n'.join([
                '1s-4.5s｜切至船长近景｜视场角29°',
                '摄影：85mm全画幅等效视角，f/2.8；画面右侧是船长面部近景，左侧海雾虚化，焦点锁双眼与唇线。',
                '运镜：固定，不推拉。',
                '演出：画外话音落耳，船长眉宇纹丝不动，肩线微不可察地放缓半分，目光死锁左侧镜头外。',
                '',
                '4.5s-12s｜切至全景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长，后景黑岩。',
                '运镜：用6.5秒缓慢后拉约1米，最后1秒停稳。',
                '演出：水手后退半步，船长持桨站定。',
                '→ 结束：最后一秒两人停稳不动，镜头静止。',
            ]),
            '1.2s-4.2s｜画外水手低声说：{The barge sails at dawn.}',
        )
        weak_fails, weak_rwarns, _ = rhythm.validate(weak_static)
        self.assertEqual(weak_fails, [], weak_fails)
        self.assertTrue(any('静脸特写递进复核' in w for w in weak_rwarns), weak_rwarns)
        weak_cwarns = lint.craft_warnings(weak_static)
        self.assertTrue(any('特写弱表情稀释风险' in w for w in weak_cwarns), weak_cwarns)

        # 1c. Natural understated 3.5s close-up (1-2 clean cues, NO muscle-zone quota!) -> 0 FAIL, 0 weak-expression WARN
        natural_static = make_clip(
            '\n'.join([
                '1s-4.5s｜切至船长近景｜视场角29°',
                '摄影：85mm全画幅等效视角，f/2.8；画面右侧是船长面部近景，左侧海雾虚化，焦点锁双眼与唇线。',
                '运镜：固定，不推拉。',
                '演出：画外话音落耳，船长垂眼顿了一息，缓缓吐出一口气后再抬眼看向左侧，嘴角轻轻收平。',
                '',
                '4.5s-12s｜切至全景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长，后景黑岩。',
                '运镜：用6.5秒缓慢后拉约1米，最后1秒停稳。',
                '演出：水手后退半步，船长持桨站定。',
                '→ 结束：最后一秒两人停稳不动，镜头静止。',
            ]),
            '1.2s-4.2s｜画外水手低声说：{The barge sails at dawn.}',
        )
        nat_fails, nat_rwarns, _ = rhythm.validate(natural_static)
        self.assertEqual(nat_fails, [], nat_fails)
        self.assertTrue(any('静脸特写递进复核' in w for w in nat_rwarns), nat_rwarns)
        self.assertFalse(any('弱表情' in w or '肌群' in w for w in lint.craft_warnings(natural_static)))

        # 2. Front-frozen delayed move + step-jump words -> WARNs (no rigid hard-kill on intentional pause-then-push)
        moving_over = make_clip(
            '\n'.join([
                '1s-6s｜切至船长近景｜视场角29°',
                '摄影：85mm全画幅等效视角，f/2.8；画面右侧是船长面部近景，左侧海雾虚化，焦点锁双眼与唇线。',
                '运镜：前3秒固定不动，第4秒至6秒才沿视线轴前推约15厘米。',
                '演出：画外话音落耳，船长冷硬警惕惯性未垮；下一瞬下眼睑极轻一跳、眼珠失焦半寸，随即重新抿唇冷盯左侧镜头外。',
                '',
                '6s-12s｜切至全景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长，后景黑岩。',
                '运镜：用5秒缓慢后拉约1米，最后1秒停稳。',
                '演出：水手后退半步，船长持桨站定。',
                '→ 结束：最后一秒两人停稳不动，镜头静止。',
            ]),
            '1.2s-5.5s｜画外水手低声说：{The barge sails at dawn with your crew chained below.}',
        )
        fails2, warns2, _ = rhythm.validate(moving_over)
        self.assertEqual(fails2, [], fails2)
        self.assertTrue(any('静脸特写递进复核' in w for w in warns2), warns2)
        c_warns = lint.craft_warnings(moving_over)
        self.assertTrue(any('起段冻结延迟运镜风险' in w for w in c_warns), c_warns)
        self.assertTrue(any('单镜多阶表情硬跳风险' in w for w in c_warns), c_warns)

        # 3. Consecutive silent face close-ups on same person totaling > 4.5s (2.5s + 2.5s = 5.0s) -> WARN (not hard FAIL)
        consec_over = make_clip(
            '\n'.join([
                '1s-3.5s｜切至船长近景｜视场角29°',
                '摄影：85mm全画幅等效视角，f/2.8；画面右侧是船长面部近景，左侧海雾虚化，焦点锁双眼与唇线。',
                '运镜：固定，不推拉。',
                '演出：画外话音落耳，船长眉心微沉、唇线收紧。',
                '',
                '3.5s-6s｜切至船长特写｜视场角84°',
                '摄影：24mm全画幅等效视角，f/2.8；贴近船长面部右侧，背景黑岩虚化，焦点锁双眼与喉结。',
                '运镜：从第3.5秒起用2.5秒持续匀速前推约10厘米。',
                '演出：随深吸气锁骨微抬，船长双唇渐松微张、眼底泛湿。',
                '',
                '6s-12s｜切至全景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/8；画面左侧是水手，右侧是船长，后景黑岩。',
                '运镜：用5秒缓慢后拉约1米，最后1秒停稳。',
                '演出：水手后退半步，船长持桨站定。',
                '→ 结束：最后一秒两人停稳不动，镜头静止。',
            ]),
            '1.2s-5.5s｜画外水手低声说：{The barge sails at dawn with your crew.}',
        )
        fails3, warns3, _ = rhythm.validate(consec_over)
        self.assertEqual(fails3, [], fails3)
        self.assertTrue(any('连续静脸停留复核' in w for w in warns3), warns3)

        # 4. Clean relay: 3.0s moving face + 2.5s hand insert + 3.0s on-camera speaker + 3.0s moving face -> 0 FAIL
        clean_relay = make_clip(
            '\n'.join([
                '1s-4s｜切至船长近景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/2.8；贴近船长面部右侧，左侧海雾虚化，焦点锁双眼与唇线。',
                '运镜：从第1秒起用3秒持续匀速前推约12厘米。',
                '演出：画外话音落耳，船长随一口加深的倒吸气胸口微抬，唇线渐松微张、眼底泛起水光。',
                '',
                '4s-6.5s｜切至手部特写｜视场角18°',
                '摄影：135mm全画幅等效视角，f/2.8；前景中央是船长紧扣木桨的双手，背景暗色衣襟虚化。',
                '运镜：固定，不推拉。',
                '演出：十指一寸寸攥紧木桨直至指节发白。',
                '',
                '6.5s-9.5s｜切至水手近景｜视场角29°',
                '摄影：85mm全画幅等效视角，f/2.8；画面左侧是面向右侧镜头外开口的水手，右侧雾墙虚化。',
                '运镜：固定，不推拉。',
                '演出：水手前倾半寸、紧盯右侧镜头外压低声音吐出后半句，唇线平稳收合。',
                '',
                '9.5s-12s｜切至船长近景｜视场角84°',
                '摄影：24mm全画幅等效视角，f/2.8；贴近船长面部右侧，背景黑岩虚化，焦点锁喉结与眉眼。',
                '运镜：从第9.5秒起用1.5秒持续匀速前推约8厘米，最后1秒停稳。',
                '演出：船长喉结深咽一口，随沉稳吐气抬正下颌、双唇抿成冷硬直线，最后一秒稳住不动。',
                '→ 结束：最后一秒船长冷眼稳立不动，镜头静止。',
            ]),
            '1.2s-3.8s｜画外水手低声说：{The barge sails at dawn.}\n6.7s-9.3s｜水手盯住画外右侧船长低声说：{Meet me at the buoy.}',
        )
        fails4, _, _ = rhythm.validate(clean_relay)
        self.assertEqual(fails4, [])
        self.assertFalse(any('硬跳风险' in w or '冻结延迟运镜' in w for w in lint.craft_warnings(clean_relay)))

    def test_high_impact_perspectives_toolbox_routing_and_lint_recognition(self):
        cam = (ROOT / 'references/director/higgsfield-camera.md').read_text(encoding='utf-8')
        for phrase in (
            '高冲击视角与动力学机位工具箱',
            '动机先于奇观，昂贵子弹不滥射',
            'FPV 穿行 / 俯冲',
            '第一人称主观（POV）',
            '虫视 / 贴地极低仰拍',
            '正顶上帝俯拍',
            '绑身镜头（Snorricam）',
            '希区柯克滑动变焦',
            '急推 / 高速甩镜',
            '荷兰角 / 贴脸鱼眼',
            '穿物过障视角',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, cam)

        anchor = 'higgsfield-camera.md#高冲击视角与动力学机位工具箱'
        for rel in (
            'references/director/cinematic-directing-craft.md',
            'references/core/load-map.md',
            'references/director/fight-camera-guide.md',
        ):
            with self.subTest(file=rel):
                self.assertIn(anchor, (ROOT / rel).read_text(encoding='utf-8'))
        self.assertIn('higgsfield-camera-catalog.md', (ROOT / 'references/core/load-map.md').read_text(encoding='utf-8'))

        # Lint recognizes high-impact moves and perspectives cleanly
        self.assertEqual(lint.camera_kind('用 3.5 秒希区柯克变焦，人物大小不变背景拉伸退远')[0], '推拉')
        self.assertEqual(lint.camera_kind('绑身镜头锁定人物面部，身后通道剧烈颠簸倒掠')[0], '手持')
        self.assertEqual(lint.camera_kind('子弹时间绕拍 90° 耗时 4 秒')[0], '环绕')

        special_angles = prompt([
            segment('0', '1', '全景', 84, '固定', picture='画面左侧是门，右侧是窗，她在中央。',
                    camera='固定，平视。', action='她站定。', expression='目光向前。', end_state=None),
            segment('1', '3', '切至虫视全景', 84, '固定', picture='18mm鱼眼虫视，贴近地面，巨塔占满画框。',
                    camera='固定，虫视。', action='巨塔阴影压近。', expression='眉心收紧。', end_state=None),
            segment('3', '5', '切至第一人称主观近景', 63, '固定', picture='第一人称主观视角，前景底部是紧握短刀的右手，对面大门轰然撞开。',
                    camera='固定，第一人称POV。', action='右手举刀格挡。', expression='呼吸急促。', end_state=None),
            segment('5', '7', '切至特写', 84, '绑身', picture='18mm鱼眼贴脸，绑身镜头锁定她的面庞。',
                    camera='绑身镜头锁定，背景走廊剧烈晃动。', action='她狂奔冲过走廊。', expression='双目圆睁。', end_state='末秒停在门前不动。'),
        ])
        self.assertEqual(lint.static_flat_warnings(special_angles), [])


if __name__ == '__main__':
    unittest.main()
