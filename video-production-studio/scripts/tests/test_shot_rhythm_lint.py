"""Variable-duration evidence regressions; no acting or speech simulation."""
import copy
from pathlib import Path
import re
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import shot_rhythm_lint as lint


def prompt(lengths,continuation=False):
    """Segments of given lengths; with continuation, segments after the first keep the same shot."""
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from studio_fixtures import prompt as build, segment
    cursor=0;segs=[]
    for i,duration in enumerate(lengths,1):
        end=cursor+duration
        size='中景' if (i==1 or continuation) else '切至中景'
        segs.append(segment(f'{cursor:g}',f'{end:g}',size,47,'固定',
            picture='母亲蹲在窝边，三只幼龙面向她，画面左侧是低芯灯。',camera='固定，平视。',
            action='母亲注视孩子。' if continuation and i>1 else '母亲完整说话，孩子注视听完。',
            expression='母亲眉眼放松，嘴角上扬。',end_state='母亲停住。'))
        cursor=end
    body=build(segs,goal='母亲告别孩子。',style='低芯灯，3200K。',consistency='母亲 1 人，幼龙 3 只。无字幕、无水印。')
    return '# Clip 1-1｜告别｜时长：'+str(cursor)+'秒\n```text\n'+body+'```\n'


def evidence(text):
    errors,warnings,shots=lint.validate(text)
    return dict(file_sha256=lint.digest(text),shots=[dict(clip_id=s['clip_id'],shot_id=s['shot_id'],time_range_seconds=[s['start'],s['end']],content_sha256=s['content_sha256'],watch_task='完整观察母亲目光交给孩子，孩子听懂才回应。',timing_basis='文字估算：完整叮嘱与气口占用4秒，待自然朗读和样片校准。',cut_reason='叮嘱末句与目光交接结束后切到孩子的同意回应。') for s in shots],equal_run_reviews=[])


class RhythmTests(unittest.TestCase):
    def test_long_shot_is_warning_not_hard_failure(self):
        errors,warnings,_=lint.validate(prompt([4,2]))
        self.assertEqual(errors,[]);self.assertTrue(any('长镜复核' in w for w in warnings))

    def test_long_shot_strict_evidence_can_pass(self):
        text=prompt([4,2]);self.assertEqual(lint.validate(text,evidence(text),True)[0],[])
        self.assertTrue(lint.validate(text,None,True)[0])

    def test_missing_long_row_fails(self):
        text=prompt([4,2]);review=evidence(text);review['shots']=[]
        self.assertTrue(any('缺少长镜' in e for e in lint.validate(text,review,True)[0]))

    def test_full_hash_content_range_and_cliche_drift_are_rejected(self):
        text=prompt([4,2]);baseline=evidence(text)
        for field,value in [('file_sha256','old'),('content_sha256','old'),('time_range_seconds',[0,3]),('cut_reason','凑30秒'),('timing_basis','对白未完')]:
            review=copy.deepcopy(baseline)
            if field=='file_sha256':review[field]=value
            else:review['shots'][0][field]=value
            with self.subTest(field=field):self.assertTrue(lint.validate(text,review,True)[0])

    def test_equal_run_warns_but_is_not_randomized_or_failed(self):
        text=prompt([3,3,3,3]);errors,warnings,_=lint.validate(text)
        self.assertEqual(errors,[]);self.assertTrue(any('等长镜头复核' in w for w in warnings))
        review=evidence(text)
        self.assertTrue(lint.validate(text,review,True)[0])
        review['equal_run_reviews']=[dict(clip_id='1-1',shot_ids=[1,2,3,4],reason='四镜对应同一重复仪式节拍，逐项核查观察任务和动作窗口后保留等长。')]
        self.assertEqual(lint.validate(text,review,True)[0],[])

    def test_varied_lengths_do_not_require_equal_run_review(self):
        text=prompt([2,4,2.5,3.5]);errors,warnings,_=lint.validate(text,evidence(text),True)
        self.assertEqual(errors,[]);self.assertFalse(any('等长' in w for w in warnings))

    def test_same_shot_rows_accumulate_without_cut_word(self):
        text=prompt([2,2],True);_,warnings,shots=lint.validate(text)
        self.assertEqual(len(shots),1);self.assertEqual(shots[0]['duration'],4)
        self.assertTrue(any('长镜' in w for w in warnings))

    def test_stage_without_cut_word_continues_the_shot(self):
        text=prompt([2,2]).replace('2s-4s｜切至中景｜','2s-4s｜中景｜')
        _,_,shots=lint.validate(text)
        self.assertEqual(len(shots),1)
        self.assertEqual(shots[0]['duration'],4)

    def test_cut_word_starts_a_new_shot(self):
        shots=lint.extract_shots(prompt([2,2]))
        self.assertEqual([s['shot_id'] for s in shots],[1,2])

    def test_clip_hard_limit_is_not_relaxed(self):
        text=prompt([31]);self.assertTrue(any('30秒' in e for e in lint.validate(text)[0]))

    def test_extra_duplicate_review_rows_fail(self):
        text=prompt([4,2]);review=evidence(text);review['shots'].append(copy.deepcopy(review['shots'][0]))
        self.assertTrue(any('重复' in e for e in lint.validate(text,review,True)[0]))

    def test_scoped_review_ignores_other_clip_warnings_not_structure(self):
        text=prompt([4,2]);other=prompt([3,3,3,3]).replace('Clip 1-1','Clip 1-2');combined=text+other
        review=evidence(text);review.update(file_sha256=lint.digest(combined),scope=['1-1'])
        self.assertEqual(lint.validate(combined,review,True,['1-1'])[0],[])
        self.assertTrue(lint.validate(combined,review,True,['1-2'])[0])
        self.assertTrue(lint.validate(combined,review,True,['1-99'])[0])

    def test_quantified_large_camera_moves_use_dynamic_thresholds(self):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from studio_fixtures import prompt as build, segment

        def make_move_clip(dur, cam):
            segs=[
                segment('0','1','全景',84,'固定',picture='画面左侧是城垛，右侧是火光，主角在中央。',
                        camera='固定，平视。',action='主角站定不动。',expression='目光向前。',end_state=None),
                segment('1',str(1+dur),'切至全景',84,'运镜',picture='前景旗杆掠过画面左侧，中景是城沿与主角，背景是火海与巨塔。',
                        camera=cam,action='主角迈上砖沿，远处攻城塔碾近。',expression='下颌紧收，眼神沉静。',end_state='末秒停稳不动。'),
            ]
            return f'# Clip 1-1｜奇观｜时长：{1+dur}秒\n```text\n'+build(segs,goal='拉升揭示攻城塔。',style='火光夜色，3200K。',consistency='主角 1 人。无字幕、无水印。')+'```\n'

        # 6s quantified crane-up (<=8s), 5s push-in (<=5s), 7s 2-step push (<=8s), 10s 180deg orbit (<=12s) -> no long-shot warn
        for dur, cam in [
            (6, '低位仰拍开始，用 5 秒向上拉升约 12 米越过垛口，最后 1 秒停住。'),
            (5, '用 4 秒缓慢前推约 30 cm，最后 1 秒停住。'),
            (7, '用 6 秒从全景推近到特写，最后 1 秒停住。'),
            (10, '用 9 秒绕主角环绕 180°，最后 1 秒停住。'),
            (6, '以约 20 km/h 低位 FPV 穿行约 30 米，最后 1 秒停住。'),
        ]:
            with self.subTest(dur=dur, cam=cam[:16]):
                text=make_move_clip(dur,cam)
                errors,warnings,_=lint.validate(text,None,True)
                self.assertEqual(errors,[])
                self.assertFalse(any('长镜复核' in w for w in warnings),warnings)

        # Exceeding dynamic threshold (9s crane-up > 8s) still triggers review
        over=make_move_clip(9,'低位仰拍开始，用 8 秒向上拉升约 20 米，最后 1 秒停住。')
        errors,warnings,_=lint.validate(over,None,True)
        self.assertTrue(errors)
        self.assertTrue(any('动态阈值 8秒' in w for w in warnings),warnings)

        # Unquantified crane-up does NOT get dynamic waiver (stays at 3s)
        unquant=make_move_clip(6,'低位仰拍，向上拉升。')
        _,warnings,_=lint.validate(unquant)
        self.assertTrue(any('长镜复核' in w and '非3秒硬上限' in w for w in warnings),warnings)

    def test_choppy_consecutive_short_cuts_warn_and_varied_pacing_passes(self):
        # 1s positioning + six 2s story cuts (13s total) -> triggers choppy-cut warning
        choppy=prompt([1,2,2,2,2,2,2])
        errors,warnings,_=lint.validate(choppy)
        self.assertEqual(errors,[])
        self.assertTrue(any('碎切节奏复核' in w for w in warnings),warnings)

        # Varied pacing with a quantified 6s crane-up -> neither choppy nor long-shot warning
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from studio_fixtures import prompt as build, segment
        segs=[
            segment('0','1','全景',84,'固定',picture='画面左侧是城垛，右侧是火光，主角在中央。',
                    camera='固定，平视。',action='主角站定不动。',expression='目光向前。',end_state=None),
            segment('1','2.5','切至极特写',18,'固定',picture='前景是焦黑砖棱，中景是握剑的手，背景火光虚化。',
                    camera='固定，微俯。',action='拇指顶开剑格半寸。',expression='指节绷白。',end_state=None),
            segment('2.5','8.5','切至全景',84,'拉升',picture='前景旗杆擦过画面左侧，中景是城沿主角，背景三座巨塔展开。',
                    camera='贴地低位仰拍，用 5 秒向上拉升约 12 米，最后 1 秒稳住。',
                    action='主角跨上砖沿，下方巨塔推开浓烟逼近。',expression='神情冷峻。',end_state=None),
            segment('8.5','10','切至极特写',18,'固定',picture='前景暗影压住半脸，中景是跳动火光的瞳孔，背景全虚。',
                    camera='固定，平视。',action='抬起下颌迎向火浪。',expression='瞳孔微缩，呼吸收停。',end_state=None),
            segment('10','13','切至近景',29,'后拉',picture='画面左侧是主角肩背，右侧留大块火海夜空。',
                    camera='用 2 秒缓慢后拉约 30 cm，最后 1 秒停住。',
                    action='长剑斜指城下不动。',expression='眉心沉定，嘴唇抿紧。',end_state='末秒静定不动。'),
        ]
        varied='# Clip 1-1｜变速奇观｜时长：13秒\n```text\n'+build(segs,goal='变速节奏揭示城下攻城塔。',style='火光夜色，3200K。',consistency='主角 1 人。无字幕、无水印。')+'```\n'
        errors,warnings,_=lint.validate(varied,None,True)
        self.assertEqual(errors,[])
        self.assertEqual(warnings,[])

    def test_consecutive_same_speaker_talking_head_chain_fails_and_lcut_passes(self):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from studio_fixtures import prompt as build, segment

        def make_dialogue_clip(segs, audio_lines):
            body=build(
                segs,
                characters='只有 2 人，不出现其他人：Commandant、Grimr。\nCommandant（身高182cm）；Grimr（身高180cm）。',
                goal='Commandant压服Grimr。',
                style='寒雾冷灰，无日光。',
                consistency='Commandant与Grimr两人。无字幕、无水印。',
                audio='对白语言：英语。\n0s-1s｜Commandant轻声：{Hm.}\n'+'\n'.join(audio_lines)+'\n现场声为校场寒风。NO BGM。',
            )
            return '# Clip 2-3｜死令｜时长：16秒\n```text\n'+body+'```\n'

        # Two consecutive Commandant tight talking-head shots (7.5s + 7.5s = 15s) -> HARD FAIL
        chained_segs=[
            segment('0','1','中全景',63,'固定',picture='画面左侧是Grimr，右侧是Commandant，后景巨笼顶梁切出画框上沿。',camera='35mm固定，平视。',action='两人静立对峙不动。',expression='神情冷硬。',end_state=None),
            segment('1','8.5','切至中近景',47,'固定',picture='越过画面右侧Grimr虚化肩背锁定左侧Commandant。',camera='50mm固定，平视。',action='Commandant直视镜头外冷声施压。',expression='灰眼冷硬，下颌紧收，双唇利落开合。',end_state=None),
            segment('8.5','16','切至近景',29,'缓推',picture='前景右下是Grimr虚化肩沿，中景左侧是Commandant。',camera='85mm用4秒缓慢前推20cm，最后停住。',action='Commandant前倾半步下达死令。',expression='眼神冰冷，咬肌收紧，合唇停稳。',end_state='最后停住。'),
        ]
        chained=make_dialogue_clip(chained_segs,[
            '1.3s-8.3s｜Commandant冷声说：{Two seasons owed to a broken garrison. The hull sails when that bird lands.}',
            '8.8s-15.8s｜Commandant压低嗓音说：{Keep that beast breathing till her keel reaches this quay or neither walks out.}',
        ])
        errors,_,_=lint.validate(chained)
        self.assertTrue(any('连续同说话人正拍拦截' in e for e in errors),errors)

        # Breaking the chain with an L-Cut listener reaction shot (画外说话 + 画内闭唇反应) -> PASS
        lcut_segs=[
            segment('0','1','中全景',63,'固定',picture='画面左侧是Grimr，右侧是Commandant，后景巨笼顶梁切出画框上沿。',camera='35mm固定，平视。',action='两人静立对峙不动。',expression='神情冷硬。',end_state=None),
            segment('1','5','切至中近景',47,'固定',picture='前景左侧是Grimr暗肩，中景右侧是Commandant。',camera='50mm固定，略仰。',action='Commandant冷声抛出欠饷事实。',expression='灰眼冷硬，下颌绷紧。',end_state=None),
            segment('5','10','切至近景',29,'固定',picture='画面左侧是Grimr正脸，背景巨笼铁栅切出画框上沿。',camera='85mm固定，略俯。',action='听见画外倒计时，Grimr双唇死抿闭口无发声，伤手握钩微颤后僵住。',expression='独眼骤沉，腮帮咬肌鼓起，鼻翼微张。',end_state=None),
            segment('10','16','切至近景',29,'缓推',picture='画面右侧是Commandant，后景巨笼铁栅压顶。',camera='85mm用4秒缓慢前推20cm，最后停住。',action='Commandant逼近半步吐出最后通牒。',expression='眼神冰冷，唇线收紧，末秒停稳。',end_state='最后停住。'),
        ]
        lcut=make_dialogue_clip(lcut_segs,[
            '1.3s-4.8s｜Commandant冷声说：{Two seasons owed to a broken garrison.}',
            '5.2s-9.6s｜画外Commandant低沉冷声说：{The royal hull sails the moment that bird lands.}',
            '10.3s-14.8s｜Commandant逼近压低嗓音说：{Keep that beast breathing till her keel reaches this quay.}',
        ])
        errors,warnings,_=lint.validate(lcut)
        self.assertEqual(errors,[],errors)
        self.assertFalse(any('连续同说话人正拍拦截' in e for e in errors))
        self.assertFalse(any('说话人独角戏复核' in w for w in warnings),warnings)


if __name__=='__main__':unittest.main()
