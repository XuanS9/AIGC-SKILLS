"""Regression tests for the 2026-11-26 first-principles audit fixes."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / 'scripts'
sys.path.insert(0, str(SCRIPTS))

import asset_basis_lint
import director_contract_lint as contract
import proofread_manifest
import seedance_lint
import shot_rhythm_lint


def _make_clip(
    *,
    people: str = '只有 2 人，不出现其他人：艾莉娅、周远。',
    segments: str,
    sound: str,
    camera_block: str = '摄影基准：数字全画幅电影机（36×24mm），球面定焦镜头；焦距为全画幅等效视角。\n各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
    goal: str = '艾莉娅与周远在办公室桌前交接文件并确认锁门状态。',
    consistency: str = '画面左右以镜头为准。无字幕、无水印。',
    extra_meta: str = '',
) -> str:
    body = f"""[参考资产]
@艾莉娅 对应 艾莉娅。本段状态：站在桌内侧。
@周远 对应 周远。本段状态：站在门内。
@办公室 对应 办公室。参考用途：办公桌、木门与窗边空间关系。

[角色]
{people}

[场景]
白天办公室。画面左侧为反锁木门，中景为办公桌，右侧为百叶窗。场景只含参考所示内容。

[生成目标]
{goal}

[具体情节]
{segments}

[视觉风格]
35mm 胶片实拍写实，窗侧自然冷灰柔光，真实织物与木纹质感。

[镜头]
{camera_block}

[声音]
{sound}

[保持一致]
{consistency}
"""
    if extra_meta:
        return f"{extra_meta.strip()}\n\n```text\n{body}```\n"
    return body


class FirstPrinciplesContractTests(unittest.TestCase):
    def test_slate_exempt_and_zero_people_skip_hm_and_positioning_warnings(self):
        segs = (
            '0s-4s｜办公室中景｜视场角47°\n'
            '摄影：50mm全画幅等效视角，f/4景深参考，摄影机距地1.4米平视，前景左侧是桌沿、中景艾莉娅与周远、背景右侧百叶窗清晰可辨。\n'
            '运镜：用4秒沿桌面平稳横移约0.5米，焦点稳定。\n'
            '演出：艾莉娅抬手合上文件夹并把文件递向画面左侧的周远，周远双手接过并后退半步稳住。\n'
            '声音：<纸页合拢轻响>。\n'
            '→ 结束：最后一秒周远双手握稳文件夹停在画面左侧，镜头停住。\n'
        )
        sound = '本段无对白（设计）。\n现场声为纸页翻动与木地板轻响。NO BGM。'
        exempt_doc = _make_clip(segments=segs, sound=sound, extra_meta='打板豁免：首帧锁图直入动作。')
        errors, count = contract.check_document(exempt_doc)
        self.assertEqual((errors, count), ([], 1))
        self.assertEqual(contract.boundary_warnings(exempt_doc), [])

        zero_doc = _make_clip(
            people='只有 0 人，不出现人物。',
            segments=(
                '0s-5s｜空办公室全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.4米平视，前景左侧是木门、中景是空办公桌、背景右侧是百叶窗，焦点覆盖全室。\n'
                '运镜：用5秒平稳前推约0.8米至办公桌边缘，末秒停稳。\n'
                '演出：百叶窗光条随风缓慢横移过空桌面，一页散落纸张被穿堂风掀动后落稳。\n'
                '声音：<微风掠过百叶窗轻响>。\n'
                '→ 结束：最后一秒纸张平贴桌面，镜头停稳。\n'
            ),
            sound=sound,
        )
        self.assertEqual(contract.check_document(zero_doc), ([], 1))
        self.assertEqual(contract.boundary_warnings(zero_doc), [])

    def test_non_optical_and_macro_headers_allowed(self):
        segs = (
            '0s-3s｜微距水珠特写｜微距\n'
            '摄影：微距近摄视角，前景叶尖清晰、背景柔化，焦点锁水珠。\n'
            '运镜：固定，不推拉。\n'
            '演出：叶尖水珠垂坠变形，滴落到下方青石面溅出细圈。\n'
            '3s-6s｜切至水墨远景｜2D平面\n'
            '摄影：2D平面水墨构图，前景左侧松枝、中景孤舟、背景右侧留白远山。\n'
            '运镜：用3秒向画面右侧平稳横摇约15度，末秒停稳。\n'
            '演出：墨色孤舟随水纹向画面右侧滑行半船身，岸边苇草微伏。\n'
            '→ 结束：最后一秒孤舟停在画面中右，镜头停稳。\n'
        )
        doc = _make_clip(
            people='只有 0 人，不出现人物。',
            segments=segs,
            sound='本段无对白（设计）。\n现场声为水滴与微风声。NO BGM。',
        )
        self.assertEqual(contract.check_document(doc), ([], 1))

    def test_music_scan_scope_diegetic_coexistence_and_conflict(self):
        base_segs = (
            '0s-1s｜办公室全景｜视场角84°\n'
            '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景左侧木门、中景办公桌前站着艾莉娅与周远、背景右侧百叶窗清晰可辨。\n'
            '运镜：固定，不推拉。\n'
            '演出：艾莉娅在桌后、周远在门边保持原位不动，艾莉娅闭唇轻应一声（此时毫无快乐可言）。\n'
            '1s-5s｜切至双人中景｜视场角47°\n'
            '摄影：50mm全画幅等效视角，f/4景深参考，摄影机距地1.4米平视，焦点锁两人。\n'
            '运镜：固定，不推拉。\n'
            '演出：艾莉娅把文件推到桌中，周远低头扫过标题并抬眼看她。\n'
            '→ 结束：最后一秒两人对视停稳，镜头停住。\n'
        )
        # Non-music parenthetical with 乐 in action + diegetic singing with NO BGM should PASS.
        ok_doc = _make_clip(
            segments=base_segs,
            sound=(
                '本段无对白（设计）。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '1s-4s｜(戏内清唱：窗外楼道隐约传来旧收音机里的女声清唱)\n'
                '现场声为纸张摩擦与空调低鸣。NO BGM。'
            ),
        )
        self.assertEqual(contract.check_document(ok_doc), ([], 1))

        # Non-diegetic music + NO BGM must FAIL.
        bad_doc = _make_clip(
            segments=base_segs,
            sound=(
                '本段无对白（设计）。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '(轻柔忧伤钢琴配乐渐入)\n'
                'NO BGM。'
            ),
        )
        errors, _ = contract.check_document(bad_doc)
        self.assertTrue(any('NO BGM' in e for e in errors), errors)

    def test_meta_terms_camera_location_dialogue_exempt_and_subtitle_ban(self):
        segs = (
            '0s-1s｜办公室全景｜视场角84°\n'
            '摄影：24mm全画幅等效视角，f/8深景深参考，低机位平视，摄影机位于门侧距地0.9米，前景左侧木门、中景办公桌与艾莉娅、周远、背景右侧窗清晰可辨。\n'
            '运镜：固定，不推拉。\n'
            '演出：艾莉娅与周远站稳不动。\n'
            '1s-5s｜切至艾莉娅近景｜视场角29°\n'
            '摄影：85mm全画幅等效视角，f/4景深参考，高机位略俯拍，焦点锁艾莉娅。\n'
            '运镜：固定，不推拉。\n'
            '演出：艾莉娅开口说出一句英文回应，视线落在画左平视镜头外。\n'
            '→ 结束：最后一秒艾莉娅闭唇停稳，镜头停住。\n'
        )
        ok_doc = _make_clip(
            segments=segs,
            sound=(
                '对白语言：英语。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '1.5s-4s｜艾莉娅平静地说：{Same as before, check the previous clip.}\n'
                '现场声为室内静噪。NO BGM。'
            ),
        )
        self.assertEqual(contract.check_document(ok_doc), ([], 1))

        # Subtitle brackets 【...】 outside dialogue must FAIL.
        sub_doc = _make_clip(
            segments=segs.replace('站稳不动。', '站稳不动，画面弹出【第一章】字样。'),
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为室内静噪。NO BGM。',
        )
        errors, _ = contract.check_document(sub_doc)
        self.assertTrue(any('【】' in e for e in errors), errors)

    def test_chinese_dialogue_lossless_split_order_and_speech_rate_and_kinship(self):
        segs = (
            '0s-1s｜办公室全景｜视场角84°\n'
            '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景左侧木门、中景办公桌与艾莉娅、周远、背景右侧窗清晰可辨。\n'
            '运镜：固定，不推拉。\n'
            '演出：两人站稳不动。\n'
            '1s-4s｜切至艾莉娅中近景｜视场角47°\n'
            '摄影：50mm全画幅等效视角，f/4景深参考，摄影机平视，焦点锁艾莉娅。\n'
            '运镜：固定，不推拉。\n'
            '演出：艾莉娅注视画左开口说话，长姐神情冷峻地抬手敲桌。\n'
            '4s-7s｜切至周远中近景｜视场角47°\n'
            '摄影：50mm全画幅等效视角，f/4景深参考，摄影机平视，焦点锁周远。\n'
            '运镜：固定，不推拉。\n'
            '演出：周远目光转向画右低声回应，末秒停稳。\n'
            '→ 结束：最后一秒周远目光定在画右，镜头停住。\n'
        )
        doc_split = _make_clip(
            segments=segs,
            sound=(
                '对白语言：中文。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '1s-3.5s｜艾莉娅冷声说：{钥匙在哪，}\n'
                '4s-6.5s｜艾莉娅逼问说：{现在交出来。}\n'
                '现场声为桌面轻敲声。NO BGM。'
            ),
        )
        self.assertEqual(contract.check_document(doc_split, dialogue_source='「钥匙在哪，现在交出来。」'), ([], 1))

        # Reversed order must FAIL even when multiset matches.
        doc_rev = _make_clip(
            segments=segs,
            sound=(
                '对白语言：中文。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '1s-3.5s｜艾莉娅逼问说：{现在交出来。}\n'
                '4s-6.5s｜艾莉娅冷声说：{钥匙在哪？}\n'
                '现场声为桌面轻敲声。NO BGM。'
            ),
        )
        rev_errors, _ = contract.check_document(doc_rev, dialogue_source='「钥匙在哪？」「现在交出来。」')
        self.assertTrue(any('顺序' in e for e in rev_errors), rev_errors)

        # Kinship pronoun warning catches 长姐 for named character.
        kin_warns = contract.kinship_pronoun_warnings(doc_split)
        self.assertTrue(any('长姐' in w for w in kin_warns), kin_warns)

        # Dense Chinese speech-rate warning (>5 chars/s).
        fast_doc = _make_clip(
            segments=segs,
            sound=(
                '对白语言：中文。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '1s-2s｜艾莉娅急促说：{现在立刻把保险柜里的所有文件全部交给我不要再拖延一秒。}\n'
                '现场声为桌面轻敲声。NO BGM。'
            ),
        )
        risk_warns = contract.risk_warnings(fast_doc)
        self.assertTrue(any('中文台词' in w for w in risk_warns), risk_warns)


class FirstPrinciplesRhythmAndPreflightTests(unittest.TestCase):
    def test_ots_listener_vo_and_stillness_exempt(self):
        # 9s VO over OTS listener must NOT trigger talking-head FAIL.
        vo_doc = _make_clip(
            segments=(
                '0s-1s｜办公室全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景左侧门、中景两人、背景窗清晰。\n'
                '运镜：固定，不推拉。\n'
                '演出：两人站稳。\n'
                '1s-10s｜切至过肩近景｜视场角29°\n'
                '摄影：85mm全画幅等效视角，f/4景深参考，前景虚焦艾莉娅肩背，中景周远正脸清晰，焦点锁周远眼部。\n'
                '运镜：用9秒沿桌面平稳缓推约0.4米至周远眼部，末秒停稳。\n'
                '演出：周远嘴唇紧闭听着画外声音，眉心逐寸收紧，手指缓缓攥住桌沿。\n'
                '→ 结束：最后一秒周远攥紧桌沿停稳，镜头停住。\n'
            ),
            sound=(
                '对白语言：中文。\n'
                '0s-1s｜艾莉娅轻声：{Hm.}\n'
                '1s-9.5s｜旁白/画外艾莉娅低声说：{从踏进这间办公室起，你就已经没有退路了，桌上的合同只是第一步。}\n'
                '现场声为钟表走针声。NO BGM。'
            ),
        )
        r_errors, _, _ = shot_rhythm_lint.validate(vo_doc)
        self.assertEqual(r_errors, [])

        # Stillness exemption downgrades >6s static silent face from FAIL to WARN.
        still_segs = (
            '0s-1s｜办公室全景｜视场角84°\n'
            '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景门、中景两人、背景窗清晰。\n'
            '运镜：固定，不推拉。\n'
            '演出：两人站稳。\n'
            '1s-8s｜切至周远特写｜视场角29°\n'
            '摄影：85mm全画幅等效视角，f/2.8浅景深参考，摄影机与周远眼同高平视，焦点锁周远眼眶。\n'
            '运镜：固定，不推拉。\n'
            '演出：周远凝望窗外光条，眼眶渐红、喉结缓慢滚动，全程未开口。\n'
            '→ 结束：最后一秒周远眼尾渗泪定住，镜头停稳。\n'
        )
        no_exempt = _make_clip(
            segments=still_segs,
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为窗外雨声。NO BGM。',
        )
        errs_no, _, _ = shot_rhythm_lint.validate(no_exempt)
        self.assertTrue(any('静脸' in e for e in errs_no), errs_no)

        with_exempt = _make_clip(
            segments=still_segs,
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为窗外雨声。NO BGM。',
            extra_meta='静默留白豁免：亲人离去后有意凝视留白，供观众消化情绪。',
        )
        errs_ex, warns_ex, _ = shot_rhythm_lint.validate(with_exempt)
        self.assertEqual(errs_ex, [])
        self.assertTrue(any('静脸特写递进复核' in w for w in warns_ex), warns_ex)

    def test_seedance_lint_preamble_mode_and_reference_caps(self):
        specs = seedance_lint.load_specs(ROOT / 'references/platform/model-specs.json')
        spec = seedance_lint.resolve_model(specs, 'seedance_2_5')

        # Preamble '推进模式：连续制作' should NOT trigger unknown-mode error.
        _, structural, _ = seedance_lint.preflight_document(
            '推进模式：连续制作\n\n```text\nA slow dolly push across a rainy alley.\n```',
            defaults=seedance_lint.Settings(duration=8),
            spec=spec,
            regime='short',
        )
        self.assertFalse(any(f.rule == 'unsupported-mode' for f in structural), structural)

        # t2v with references must FAIL; omni_reference with 本段无参考资产 must FAIL; >50 refs must FAIL.
        _, s_t2v, _ = seedance_lint.preflight_document(
            '@Hero walks slowly down a rainy alley as the camera tracks beside him.',
            defaults=seedance_lint.Settings(mode='t2v', duration=8),
            spec=spec,
            regime='short',
        )
        self.assertTrue(any(f.rule == 't2v-forbids-references' for f in s_t2v), s_t2v)

        _, s_omni0, _ = seedance_lint.preflight_document(
            '本段无参考资产。A slow dolly push across an empty rainy alley.',
            defaults=seedance_lint.Settings(mode='omni_reference', duration=8),
            spec=spec,
            regime='short',
        )
        self.assertTrue(any(f.rule == 'omni-reference-requires-ref' for f in s_omni0), s_omni0)

        many_refs = ' '.join(f'@Asset{i}' for i in range(51)) + ' walk down a rainy alley with slow dolly push.'
        _, s_cap, _ = seedance_lint.preflight_document(
            many_refs,
            defaults=seedance_lint.Settings(mode='omni_reference', duration=8),
            spec=spec,
            regime='short',
        )
        self.assertTrue(any(f.rule == 'references-exceed-model-cap' for f in s_cap), s_cap)


class FirstPrinciplesAssetAndStudioCheckTests(unittest.TestCase):
    def test_asset_basis_fixed_arch_light_opt_in_and_negation(self):
        # Un-opted wall sconce fails even after 不远处; opted-in 固定实景光源 passes.
        errs_bad = asset_basis_lint.check_scene_prompt_craft(
            '中世纪石厅空景，不远处墙面挂着燃烧的壁灯与烛台，高大石拱门与长台阶。'
        )
        self.assertTrue(any('可见光源' in e or '壁灯' in e for e in errs_bad), errs_bad)

        errs_opt = asset_basis_lint.check_scene_prompt_craft(
            '中世纪石厅空景，固定实景光源：廊柱内置嵌入式壁灯提供恒定弱暖光，高大石拱门与长台阶。'
        )
        self.assertFalse(any('可见光源' in e or '壁灯' in e for e in errs_opt), errs_opt)

        errs_neg = asset_basis_lint.check_scene_prompt_craft(
            '中世纪石厅空景，无可见火苗或壁灯，冷青天光由高窗斜射而入。'
        )
        self.assertFalse(any('可见光源' in e or '壁灯' in e for e in errs_neg), errs_neg)

    def test_proofread_manifest_hardening(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / 'clip.md'
            mf = t / 'manifest.json'
            doc = _make_clip(
                segments=(
                    '0s-1s｜办公室全景｜视场角84°\n'
                    '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景左侧木门、中景两人、背景右侧窗清晰。\n'
                    '运镜：固定，不推拉。\n'
                    '演出：两人站稳。\n'
                    '1s-5s｜切至双人中景｜视场角47°\n'
                    '摄影：50mm全画幅等效视角，f/4景深参考，摄影机平视，焦点锁两人。\n'
                    '运镜：固定，不推拉。\n'
                    '演出：艾莉娅把文件推给周远，周远接住文件点头。\n'
                    '→ 结束：最后一秒周远双手握稳文件，镜头停住。\n'
                ),
                sound=(
                    '对白语言：中文。\n'
                    '0s-1s｜艾莉娅轻声：{Hm.}\n'
                    '1.5s-4s｜艾莉娅平静地说：{收好这份文件。}\n'
                    '现场声为纸页声。NO BGM。'
                ),
            )
            full_text = '# Clip 1-1｜测试\n\n```text\n' + doc + '```\n'
            # Write with UTF-8 BOM to verify BOM handling end-to-end.
            p.write_text('\ufeff' + full_text, encoding='utf-8')

            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / 'studio_check.py'), '--file', str(p), '--scaffold-manifest', str(mf), '--require-shot-reviews'],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            m = json.loads(mf.read_text(encoding='utf-8'))
            rec = m['reviews']['1-1']

            # Clip-level unresolved findings must FAIL.
            rec['status'] = 'reviewed'
            rec['summary'] = '已逐镜复核正文与接缝。'
            rec['findings'] = ['尚未修复的穿帮']
            mf.write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
            errs = proofread_manifest.validate(p, mf)
            self.assertTrue(any('findings' in e for e in errs), errs)

            # 1-char evidence '。' must FAIL; real dialogue line in [声音] must PASS.
            rec['findings'] = []
            def _shot_row(sid: int, ev: str) -> dict:
                row = {'shot_id': sid, 'status': 'reviewed', 'findings': [], 'decision': '保留'}
                for field in proofread_manifest.SHOT_EVIDENCE_FIELDS:
                    row[field] = {'evidence': ev, 'assessment': '已按本镜正文核对。'}
                return row

            rec['shot_reviews'] = [_shot_row(1, '。'), _shot_row(2, '。')]
            mf.write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
            errs_short = proofread_manifest.validate(p, mf, require_shot_reviews=True)
            self.assertTrue(any('至少4字符' in e for e in errs_short), errs_short)

            rec['shot_reviews'] = [_shot_row(1, '两人站稳'), _shot_row(2, '收好这份文件')]
            mf.write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
            self.assertEqual(proofread_manifest.validate(p, mf, require_shot_reviews=True), [])

    def test_studio_check_beat_plan_and_model_alias_and_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            clip_path = t / 'clip.md'
            doc = _make_clip(
                segments=(
                    '0s-1s｜办公室全景｜视场角84°\n'
                    '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景左侧门、中景两人、背景右侧窗清晰。\n'
                    '运镜：固定，不推拉。\n'
                    '演出：两人站稳。\n'
                    '1s-6s｜切至双人中景｜视场角47°\n'
                    '摄影：50mm全画幅等效视角，f/4景深参考，摄影机平视，焦点锁两人。\n'
                    '运镜：用5秒缓慢前推约0.5米，末秒停稳。\n'
                    '演出：艾莉娅推过文件，周远双手接稳并抬头看向艾莉娅。\n'
                    '→ 结束：最后一秒周远双手握稳文件，镜头停住。\n'
                ),
                sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为纸页声。NO BGM。',
            )
            full_text = '# Clip 1-1｜测试\n\n时长：6秒\n\n```text\n' + doc + '```\n'
            clip_path.write_text('\ufeff' + full_text, encoding='utf-8')
            beat_plan = t / 'beat-plan.json'
            beat_plan.write_text(json.dumps({
                'schema_version': 1,
                'version': 'scene-v1',
                'state': 'locked',
                'scope': 'Clip 1-1 测试',
                'scene_duration_seconds': 5,
                'clip_scope': ['1-1'],
                'prompt_sha256': {str(clip_path): proofread_manifest.digest(full_text)},
                'beats': [
                    {
                        'id': 'handover',
                        'edit_range': [0, 5],
                        'budget_seconds': 5,
                        'change': '文件交接完成',
                        'required': ['文件推过桌面并被双手接稳'],
                        'omit': ['无冗余铺垫'],
                        'parallel': ['无其他行动线'],
                        'timing_basis': '五秒完成推文件、接稳与对视',
                    }
                ],
                'shot_mapping': [
                    {
                        'clip_id': '1-1',
                        'shot_id': 2,
                        'beat_id': 'handover',
                        'source_range': [1, 6],
                        'edit_range': [0, 5],
                    }
                ],
                'excluded_source_ranges': [
                    {'clip_id': '1-1', 'source_range': [0, 1], 'reason': '打板定场秒'}
                ],
                'events': [
                    {'id': 'push_file', 'lane': '艾莉娅', 'story_range': [0, 2], 'depends_on': []},
                    {'id': 'receive_file', 'lane': '周远', 'story_range': [2, 5], 'depends_on': ['push_file']},
                ],
            }, ensure_ascii=False), encoding='utf-8')

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / 'studio_check.py'),
                    '--file', str(clip_path),
                    '--model', 'Seedance 2.5',
                    '--duration', '6',
                    '--beat-plan', str(beat_plan),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn('beat_budget', proc.stdout)

    def test_new_guides_and_model_specs_wired(self):
        load_map = (ROOT / 'references/core/load-map.md').read_text(encoding='utf-8')
        self.assertTrue((ROOT / 'references/platform/jimeng-seedream.md').is_file())
        self.assertTrue((ROOT / 'references/director/production-special-scenarios.md').is_file())
        self.assertIn('jimeng-seedream.md', load_map)
        self.assertIn('production-special-scenarios.md', load_map)

        specs = json.loads((ROOT / 'references/platform/model-specs.json').read_text(encoding='utf-8'))
        for model in specs['models']:
            if model['id'].startswith('seedance_'):
                self.assertIn('reference_limits', model, model['id'])

    def test_rigid_occlusion_zorder_and_bar_penetration(self):
        # 1) Dragon snout crossing narrow cage bars + missing Z-order must WARN.
        bad_doc = _make_clip(
            segments=(
                '0s-1s｜船舱全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/5.6深景深参考，左铁笼内伏卧巨龙、右艾莉娅蹲立。\n'
                '运镜：固定，不推拉。\n'
                '演出：双方静定。\n'
                '1s-5s｜切至巨龙抵栅中景｜视场角63°\n'
                '摄影：35mm全画幅等效视角，f/4景深参考，左侧深笼内粉色巨龙Ember将宽大鼻端挤穿暗铁竖栅窄隙望向右侧。\n'
                '运镜：固定，不推拉。\n'
                '演出：笼内巨龙将粉鼻挤出铁栅喘息。\n'
                '→ 结束：最后一秒双方停稳，镜头停住。\n'
            ),
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为寒风与铁链声。NO BGM。',
            consistency='左笼右人方位不变，不容整头探出。无字幕、无水印。',
        )
        bad_warns = contract.rigid_occlusion_warnings(bad_doc)
        self.assertTrue(any('大头/巨兽穿越窄栅' in w for w in bad_warns), bad_warns)
        self.assertTrue(any('否定触发风险' in w for w in bad_warns), bad_warns)
        self.assertTrue(any('缺前层刚体遮挡层序声明' in w for w in bad_warns), bad_warns)

        # 2) Human hand reaching in + dragon kept inside bars + explicit Z-order or inside-cage camera must PASS cleanly.
        good_doc = _make_clip(
            segments=(
                '0s-1s｜船舱全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/5.6深景深参考，左铁笼内伏卧巨龙、右艾莉娅蹲立。\n'
                '运镜：固定，不推拉。\n'
                '演出：双方静定。\n'
                '1s-3.5s｜切至隔栅中景｜视场角63°\n'
                '摄影：35mm全画幅等效视角，f/4景深参考，最前景数根粗黑暗铁竖栅自画框最上沿笔直贯穿至最下沿、毫无间断地垂直遮挡在龙首与双角正前方，艾莉娅右掌穿过铁栅窄隙伸进笼内轻抚贴压铁条内侧面的龙鼻。\n'
                '运镜：固定，不推拉。\n'
                '演出：整颗龙首与双角完整留在铁栅内侧后方，仅吻端贴压铁条内侧面轻喘，自龙吻呛出滚滚黑烟穿过铁栅缝隙飘落。\n'
                '3.5s-6s｜切至笼内龙首特写｜视场角29°\n'
                '摄影：85mm全画幅等效视角，f/2.8浅景深参考，摄影机置入铁笼内部低位平拍龙首，前景右缘虚化切入单根暗铁竖栅与伸入笼内的人手。\n'
                '运镜：固定，不推拉。\n'
                '演出：龙眼穿过铁栅缝隙望向右侧，呼吸放缓。\n'
                '→ 结束：最后一秒双方稳停，镜头停住。\n'
            ),
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为寒风与铁链声。NO BGM。',
            consistency='整颗龙首与双角完整留在暗铁竖栅内侧后方。无字幕、无水印。',
        )
        good_warns = contract.rigid_occlusion_warnings(good_doc)
        self.assertEqual(good_warns, [], good_warns)

    def test_protagonist_presence_anti_npc_filler_gate(self):
        import studio_check
        reg = {
            'assets': [
                {'type': 'C', 'name': '艾莉娅', 'handle': '@艾莉娅'},
                {'type': 'P', 'name': '木船', 'handle': '@木船'},
                {'type': 'S', 'name': '码头', 'handle': '@码头'},
            ]
        }
        npc_body = (
            '[参考资产]\n@木船 对应 木船。\n@码头 对应 码头。\n\n'
            '[具体情节]\n0s-1s｜全景｜视场角84°\n摄影：24mm。\n运镜：固定。\n演出：静定。\n'
            '1s-20s｜切至中景｜视场角63°\n摄影：35mm。\n运镜：固定。\n演出：水手奔跑。\n→ 结束：收稳。\n'
        )
        lead_body = (
            '[参考资产]\n@艾莉娅 对应 艾莉娅。\n@码头 对应 码头。\n\n'
            '[具体情节]\n0s-1s｜全景｜视场角84°\n摄影：24mm。\n运镜：固定。\n演出：静定。\n'
            '1s-20s｜切至近景｜视场角47°\n摄影：50mm。\n运镜：固定。\n演出：艾莉娅抬头望火海。\n→ 结束：收稳。\n'
        )
        # 1) Two consecutive NPC-only clips (40s total) MUST HARD FAIL.
        two_npc = f'# Clip 7-1｜甲｜时长：20秒\n\n```text\n{npc_body}```\n\n# Clip 7-2｜乙｜时长：20秒\n\n```text\n{npc_body}```\n'
        fails, warns = studio_check.check_protagonist_presence(two_npc, reg)
        self.assertTrue(any('连续主角空窗' in f for f in fails), fails)
        self.assertEqual(len(warns), 2, warns)

        # 2) Single NPC-only clip (>15s) followed by protagonist clip -> 0 FAIL, 1 WARN.
        one_npc = f'# Clip 7-1｜甲｜时长：20秒\n\n```text\n{npc_body}```\n\n# Clip 7-2｜乙｜时长：20秒\n\n```text\n{lead_body}```\n'
        fails2, warns2 = studio_check.check_protagonist_presence(one_npc, reg)
        self.assertEqual(fails2, [], fails2)
        self.assertEqual(len(warns2), 1, warns2)

        # 3) Explicit exemption outside fence clears FAIL/WARN cleanly.
        exempt_doc = (
            f'# Clip 7-1｜甲｜时长：20秒\n纯环境/群演建立豁免：开篇宏观建立港口格局。\n\n```text\n{npc_body}```\n\n'
            f'# Clip 7-2｜乙｜时长：20秒\n\n```text\n{lead_body}```\n'
        )
        fails3, warns3 = studio_check.check_protagonist_presence(exempt_doc, reg)
        self.assertEqual(fails3, [], fails3)
        self.assertEqual(warns3, [], warns3)

        # 4) Merged protagonist-anchored clips -> 0 FAIL, 0 WARN.
        clean_doc = f'# Clip 7-1｜甲｜时长：20秒\n\n```text\n{lead_body}```\n'
        fails4, warns4 = studio_check.check_protagonist_presence(clean_doc, reg)
        self.assertEqual((fails4, warns4), ([], []))

    def test_inblock_clip_title_line1_allowed_and_id_checked(self):
        base = _make_clip(
            segments=(
                '0s-1s｜办公室全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/8深景深参考，摄影机距地1.5米平视，前景左侧门、中景两人、背景窗清晰。\n'
                '运镜：固定，不推拉。\n'
                '演出：两人站稳。\n'
                '1s-5s｜切至双人中景｜视场角47°\n'
                '摄影：50mm全画幅等效视角，f/4景深参考，摄影机平视，焦点锁两人。\n'
                '运镜：固定，不推拉。\n'
                '演出：艾莉娅把文件推给周远，周远接住文件点头。\n'
                '→ 结束：最后一秒周远双手握稳文件，镜头停住。\n'
            ),
            sound='对白语言：中文。\n0s-1s｜艾莉娅轻声：{Hm.}\n1.5s-4s｜艾莉娅平静地说：{收好这份文件。}\n现场声为纸页声。NO BGM。',
        )
        # Matching line-1 Clip header inside fence PASSES cleanly.
        ok_doc = f'# Clip 8-1｜递交文件｜时长：5秒\n\n```text\nClip 8-1｜递交文件\n\n{base}```\n'
        self.assertEqual(contract.check_document(ok_doc), ([], 1))

        # Mismatched Clip ID inside fence MUST FAIL.
        bad_id = f'# Clip 8-2｜递交文件｜时长：5秒\n\n```text\nClip 8-1｜递交文件\n\n{base}```\n'
        errs_id, _ = contract.check_document(bad_id)
        self.assertTrue(any('不一致' in e for e in errs_id), errs_id)

        # Arbitrary stray text before [参考资产] still MUST FAIL.
        stray = f'# Clip 8-1｜递交文件｜时长：5秒\n\n```text\n随便写一行说明\n\n{base}```\n'
        errs_stray, _ = contract.check_document(stray)
        self.assertTrue(any('未归属内容' in e for e in errs_stray), errs_stray)

    def test_first_principles_clip82_four_root_cause_guards(self):
        # 1) Spatial carrier omission, 2) extreme-crisis closed-lip freeze,
        # 3) prolonged/repeated aiming stall without release, 4) tail sprint <1.0s settle.
        bad_clip = '\n'.join([
            '# Clip 8-2｜根因回归测试｜时长：15秒',
            '```text',
            '[参考资产]',
            '@Runa 对应 Runa。',
            '@卡里 对应 卡里。',
            '@Grimr 对应 Grimr。',
            '@断柄登船重斧 对应 断柄登船重斧。',
            '@重型运龙囚笼 对应 重型运龙囚笼。本段状态：于左侧泊位囚舰中甲板货井熊熊燃烧。',
            '@烬港海门泊位与卸料岸 对应 烬港海门泊位与卸料岸。',
            '',
            '[角色]',
            '只有 3 人，不出现其他人：Runa、卡里、Grimr。',
            '',
            '[场景]',
            '外景火海泊位与卸料岸。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            '火海绝望中Grimr端弩瞄准，卡里死拽苦劝，Runa甩手猛扑死角。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；左侧泊位囚舰着火铁笼，中央卸料岸Runa与卡里，右侧Grimr。',
            '运镜：固定，不推拉。',
            '演出：三人静定不动。',
            '',
            '1s-4.8s｜切至Grimr端弩瞄准特写｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；右侧货箱暗影中Grimr托紧手弩平瞄左下方。',
            '运镜：用3.8秒缓推约12厘米。',
            '演出：Grimr独眼半眯稳托步兵手弩瞄向左下方。',
            '',
            '4.8s-8.8s｜切至Runa闭唇特写｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；前景右侧卡里死拽她衣袖，画面偏左Runa双唇紧抿全程静默。',
            '运镜：固定，不推拉。',
            '演出：火海烈焰中Runa双唇死抿不发一声、僵立在血泥里一步未退，眼睫微颤。',
            '',
            '8.8s-12.0s｜切至高台绞盘弩上弦中景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/4；右上方高台绞盘弩咯吱上弦俯瞄火笼。',
            '运镜：用3.2秒缓慢上推约15厘米。',
            '演出：绞盘铁齿咯吱上弦瞄向火笼。',
            '',
            '12.0s-15.0s｜切至扑向死角中景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/4；前景左侧车轴石桩，右侧Runa持斧猛扑向左前方死角。',
            '运镜：第12.0秒至14.4秒同步向左跟移约1.4米，第14.4秒至15.0秒镜头收稳不动。',
            '演出：Runa踩溅血泥拼命猛扑冲过石面抵近死角。',
            '→ 结束：Runa扑抵死角喘息，镜头收稳。',
            '',
            '[视觉风格]',
            '写实暗色影调。火光冷雾。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜卡里轻声：{Hm.}',
            '5.0s-8.5s｜画外卡里嘶喊：{Leave it!}',
            '现场声为烈焰呼啸。NO BGM。',
            '',
            '[保持一致]',
            '仅3人。无字幕、无水印。',
            '```',
        ])
        self.assertEqual(contract.check_document(bad_clip), ([], 1))
        warns = contract.boundary_warnings(bad_clip)
        self.assertTrue(any('物理宿主载体脱落风险' in w for w in warns), warns)
        self.assertTrue(any('高烈度生死危机反木头人预警' in w for w in warns), warns)
        self.assertTrue(any('杀机时钟预警' in w for w in warns), warns)
        self.assertTrue(any('尾镜高速位移刹停不足风险' in w for w in warns), warns)

        # Clean fixed version: binds @王室改装囚舰, emotional breakdown instead of closed-lip freeze,
        # short single lock-on at tail (settled independent tail shot) -> zero of the 4 warnings.
        good_clip = '\n'.join([
            '# Clip 8-2｜根因修复通过｜时长：14秒',
            '```text',
            '[参考资产]',
            '@Runa 对应 Runa。',
            '@卡里 对应 卡里。',
            '@Grimr 对应 Grimr。',
            '@王室改装囚舰 对应 王室改装囚舰。本段状态：漂浮于左侧深水泊位，高耸船舷与中甲板货井托住着火铁笼，船尾粗缆跨黑水连向岸上石桩。',
            '@重型运龙囚笼 对应 重型运龙囚笼。本段状态：稳置于左侧漂浮囚舰中甲板货井熊熊燃烧。',
            '@烬港海门泊位与卸料岸 对应 烬港海门泊位与卸料岸。',
            '',
            '[角色]',
            '只有 3 人，不出现其他人：Runa、卡里、Grimr。',
            '',
            '[场景]',
            '外景火海泊位与卸料岸，十余步深黑海水隔开岸边石桩与漂浮在海面的高舷囚舰。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            '卡里死拽崩泪挣扎的Runa，Runa甩手抓斧冲抵车轴死角，暗影Grimr顺势抬弩锁死准备扣机。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；左侧深黑海水上漂浮高舷囚舰与船中火笼，中央岸边石桩前Runa与卡里，右侧Grimr。',
            '运镜：固定，不推拉。',
            '演出：三人静定不动。',
            '',
            '1s-6s｜切至Runa崩泪挣扎特写｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；前景右侧卡里死拽她衣袖，画面偏左Runa满眼通红泪水决堤、拼命前倾挣扯。',
            '运镜：从第1秒起用5秒随她剧烈挣扎微手持跟近约12厘米。',
            '演出：火海烈焰映脸，Runa眼眶爆红滚泪、眉心痛苦挤紧、胸口剧烈抽搐喘息、咬颤下唇拼命朝左侧海面火舰前扑挣扯。',
            '',
            '6s-11.5s｜切至甩手冲抵车轴死角中景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/4；前景左侧石桩与翻车车轴，右侧Runa甩脱卡里抓起48厘米断柄重斧扑抵车轴死角跪稳。',
            '运镜：第6.0秒至10.0秒向左跟移约1.4米，第10.0秒至11.5秒稳住。',
            '演出：Runa甩脱卡里抓斧快步冲抵车轴死角，第10.0秒单膝重重跪稳车轮两寸前握紧重斧抬头喘息。',
            '',
            '11.5s-14.0s｜切至东侧暗影Grimr抬弩锁靶特写｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；右侧货箱暗影孤灯旁Grimr顺着她冲出掩体的身影猛然抬起手弩指向左下方，背景左侧火光虚化。',
            '运镜：固定，不推拉。',
            '演出：Grimr独眼寒光一凝，伤掌顺势压上锻铁扳机稳稳锁住左下方目标，第13.0秒至14.0秒全臂稳如铁石蓄势待发。',
            '→ 结束：Grimr在货箱孤灯暗影中稳托步兵手弩、食指压实扳机，镜头静止。',
            '',
            '[视觉风格]',
            '写实暗色影调。火光冷雾。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜卡里轻声：{Hm.}',
            '1.5s-5.5s｜画外卡里嘶喊：{Leave it!}',
            '现场声为烈焰呼啸与湿靴踏泥声。NO BGM。',
            '',
            '[保持一致]',
            '仅3人。无字幕、无水印。',
            '```',
        ])
        self.assertEqual(contract.check_document(good_clip), ([], 1))
        good_warns = contract.boundary_warnings(good_clip)
        for token in ('物理宿主载体脱落风险', '高烈度生死危机反木头人预警', '杀机时钟预警', '尾镜高速位移刹停不足风险'):
            self.assertFalse(any(token in w for w in good_warns), good_warns)

        # Rules are anchored in narrative-planning.md & production-checks.md
        np_text = (ROOT / 'references/director/narrative-planning.md').read_text(encoding='utf-8')
        pc_text = (ROOT / 'references/review/production-checks.md').read_text(encoding='utf-8')
        for phrase in ('物理宿主载体绑定律', '尾镜物理刹停律', '杀机时钟律'):
            self.assertIn(phrase, np_text)
            self.assertIn(phrase, pc_text)
        self.assertIn('高烈度生死危机反木头人红线', pc_text)

    def test_single_shot_gaze_geometry_and_vocative_response_closure_guards(self):
        # Bad: coaxial closeup + fire in background while speaking toward fire + calls Ember with no post-speech Ember shot
        bad_83 = '\n'.join([
            '# Clip 8-3｜视线与闭环反例｜时长：14秒',
            '```text',
            '[参考资产]',
            '@Runa 对应 Runa。',
            '@Ember巨龙 对应 Ember巨龙。',
            '',
            '[角色]',
            '只有 1 人，不出现其他人：Runa。',
            '',
            '[场景]',
            '外景火海泊位与石岸。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            'Runa隔海含泪低语嘱托Ember后举斧。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；左侧火海囚舰Ember，中央岸边Runa。',
            '运镜：固定，不推拉。',
            '演出：Runa跪立不动。',
            '',
            '1s-4.5s｜切至Ember凝望中近景｜视场角47°',
            '摄影：50mm全画幅等效视角，f/2.8；前景铁栅，中景左侧Ember望向右岸。',
            '运镜：固定，不推拉。',
            '演出：Ember伸颈望向右侧石岸。',
            '',
            '4.5s-10s｜切至Runa含泪低语特写｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；摄影机贴近Runa面庞略仰同轴特写，画面中央偏右紧框她面庞，背景左侧虚化翻涌着赤红火海。',
            '运镜：从第4.5秒起用5.5秒极缓前推约12厘米。',
            '演出：迎着左侧镜头外火笼方向，Runa热泪滚落极轻低语。',
            '',
            '10s-14s｜切至Runa撑轮举斧中景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/4；前景主缆，中央Runa高举重斧。',
            '运镜：固定，不推拉。',
            '演出：Runa高举重斧准备劈缆，末秒稳住不动。',
            '→ 结束：Runa举斧停稳，镜头静止。',
            '',
            '[视觉风格]',
            '写实暗色影调。火光冷雾。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜Runa轻声：{Hm.}',
            '6.0s-9.2s｜Runa含泪低语：{Live, Ember. Just live.}',
            '现场声为海风火浪。NO BGM。',
            '',
            '[保持一致]',
            '仅1人。无字幕、无水印。',
            '```',
        ])
        self.assertEqual(contract.check_document(bad_83), ([], 1))
        warns = contract.boundary_warnings(bad_83)
        self.assertTrue(any('同轴盯镜风险' in w for w in warns), warns)
        self.assertTrue(any('说话方向与背景火海倒置风险' in w for w in warns), warns)
        self.assertTrue(any('点名呼唤缺少听后反应闭环' in w and 'Ember' in w for w in warns), warns)

        # Fixed: off-axis gaze toward upper-left firelight (wagon wheel dark shadow in right background) + post-speech Ember reaction shot
        good_83 = '\n'.join([
            '# Clip 8-3｜视线与闭环修复｜时长：15秒',
            '```text',
            '[参考资产]',
            '@Runa 对应 Runa。',
            '@Ember巨龙 对应 Ember巨龙。',
            '',
            '[角色]',
            '只有 1 人，不出现其他人：Runa。',
            '',
            '[场景]',
            '外景火海泊位与石岸。场景只含参考所示内容，不增加家具或房间。',
            '',
            '[生成目标]',
            'Runa仰望左上方火船含泪低语嘱托Ember，Ember听声悲鸣回应后Runa举斧。',
            '',
            '[具体情节]',
            '0s-1s｜全景｜视场角84°',
            '摄影：24mm全画幅等效视角，f/5.6；左侧火海囚舰Ember，中央岸边Runa。',
            '运镜：固定，不推拉。',
            '演出：Runa跪立不动。',
            '',
            '1s-6.5s｜切至Runa仰望左上含泪低语特写｜视场角29°',
            '摄影：85mm全画幅等效视角，f/2.8；摄影机架于Runa左前略高偏轴斜拍，画面偏右Runa转脸仰望画面左上方镜头外，左前方火船橙光照亮她泪颊，背景右侧为暗影中的翻倒车轮与带血箭杆。',
            '运镜：从第1秒起用5.5秒极缓前推约12厘米。',
            '演出：Runa目光死锁左上方镜头外、滚落热泪咬牙含泪吐出低声嘱托。',
            '',
            '6.5s-10.5s｜切至船笼Ember听声悲鸣回应中近景｜视场角47°',
            '摄影：50mm全画幅等效视角，f/2.8；前景单根烧红竖栅贯穿上下遮挡在龙首外侧，中景偏左Ember望向画面右下方石岸方向。',
            '运镜：固定，不推拉。',
            '演出：闻母亲低唤，Ember琥珀瞳骤缩发出低沉呜咽悲鸣，龙首贴着滚烫铁条内侧微微低蹭停住撞栏。',
            '',
            '10.5s-15s｜切至Runa撑轮举斧中景｜视场角63°',
            '摄影：35mm全画幅等效视角，f/4；前景主缆，中央Runa高举重斧。',
            '运镜：固定，不推拉。',
            '演出：Runa高举重斧准备劈缆，末秒稳住不动。',
            '→ 结束：Runa举斧停稳，镜头静止。',
            '',
            '[视觉风格]',
            '写实暗色影调。火光冷雾。',
            '',
            '[镜头]',
            '摄影基准：ARRI Alexa 65，16:9，Primo 70。各段视场角段内不漂移，一段只做一个主运动。只在指定处切镜，镜头不会自行切换。',
            '',
            '[声音]',
            '对白语言：英语。',
            '0s-1s｜Runa轻声：{Hm.}',
            '2.0s-5.2s｜Runa仰望左上方火笼含泪低语：{Live, Ember. Just live.}',
            '现场声为海风火浪与低沉龙呜咽。NO BGM。',
            '',
            '[保持一致]',
            '仅1人。无字幕、无水印。',
            '```',
        ])
        self.assertEqual(contract.check_document(good_83), ([], 1))
        good_warns = contract.boundary_warnings(good_83)
        for token in ('同轴盯镜风险', '说话方向与背景火海倒置风险', '点名呼唤缺少听后反应闭环', '未写清视线落点方向'):
            self.assertFalse(any(token in w for w in good_warns), good_warns)

        sd_text = (ROOT / 'references/director/directorial-shot-design.md').read_text(encoding='utf-8')
        pc_text = (ROOT / 'references/review/production-checks.md').read_text(encoding='utf-8')
        self.assertIn('视线与背景拓扑锁死律', sd_text)
        self.assertIn('关系与物理阻隔优先同框全景律', sd_text)
        self.assertIn('点名呼唤与核心情感句必须有听后反应闭环', sd_text)
        self.assertIn('单人说话视线与背景拓扑锁死律', pc_text)
        self.assertIn('关系与物理阻隔优先同框全景律', pc_text)
        self.assertIn('点名呼唤与情感核心句听后反应闭环', pc_text)

    def test_director_first_principles_constitution_and_shot_scale_law(self):
        sd = (ROOT / 'references/director/directorial-shot-design.md').read_text(encoding='utf-8')
        craft = (ROOT / 'references/director/cinematic-directing-craft.md').read_text(encoding='utf-8')
        cam = (ROOT / 'references/director/higgsfield-camera.md').read_text(encoding='utf-8')
        pc = (ROOT / 'references/review/production-checks.md').read_text(encoding='utf-8')
        tpl = (ROOT / 'references/compiler/template-general-director-2-5.md').read_text(encoding='utf-8')
        rhythm = (ROOT / 'references/director/shot-rhythm.md').read_text(encoding='utf-8')

        for token in ('导演第一性原理宪章', 'L1 > L2 > L3 > L4', '先锁逐镜《景别骨架》', '外扩型高潮', '内爆型高潮', '情越重，镜越远'):
            self.assertIn(token, sd)
        self.assertIn('外扩型高潮', craft)
        self.assertIn('画大声轻', craft)
        self.assertIn('史诗广角全景 / 代价后拉', cam)
        self.assertIn('60 秒闭眼放电影终审', pc)
        self.assertIn('先审景别再审正文', pc)
        self.assertIn('景别骨架', tpl)
        self.assertIn('4–6 镜大气呼吸', rhythm)

        entry = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        sa = (ROOT / 'references/core/sample-approval.md').read_text(encoding='utf-8')
        wf = (ROOT / 'references/core/studio-workflow.md').read_text(encoding='utf-8')
        pw = (ROOT / 'references/core/project-workspace.md').read_text(encoding='utf-8')
        self.assertIn('全集蓝图先行', entry)
        self.assertIn('蓝图/', entry)
        self.assertIn('全集蓝图先行', sa)
        self.assertIn('蓝图/', pw)
        self.assertIn('严禁偷改蓝图景别', wf)
        self.assertIn('场级视觉尺度基调', wf)
        self.assertIn('蓝图红队', pc)
        self.assertIn('传声物理', pc)
        self.assertIn('声音真空', pc)

    def test_youtube_safe_anti_gore_guard(self):
        gore_clip = _make_clip(
            segments=(
                '0s-1s｜全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/5.6；左侧石柱，中景艾莉娅跪于血泥青石，右侧周远。\n'
                '运镜：固定，不推拉。\n'
                '演出：两人静定。\n'
                '1s-5s｜切至中景｜视场角63°\n'
                '摄影：35mm全画幅等效视角，f/4；前景石桩，中景艾莉娅左肩中箭，身后插着带血箭杆。\n'
                '运镜：固定，不推拉。\n'
                '演出：重箭撕裂艾莉娅左肩皮肉，温血溅上侧脸，鲜血狂涌浸透左袖，血污左掌撑地。\n'
                '→ 结束：最后一秒浴血艾莉娅跪稳不动，镜头静止。\n'
            ),
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为寒风声。NO BGM。',
        )
        warns = contract.gore_youtube_safety_warnings(gore_clip)
        self.assertTrue(any('YouTube黄标风险' in w for w in warns), warns)
        self.assertTrue(any('YouTube黄标风险' in w for w in contract.boundary_warnings(gore_clip)))

        # PG-13 restrained version passes cleanly with 0 warnings.
        safe_clip = _make_clip(
            segments=(
                '0s-1s｜全景｜视场角84°\n'
                '摄影：24mm全画幅等效视角，f/5.6；左侧石柱，中景艾莉娅跪于湿滑泥泞青石，右侧周远。\n'
                '运镜：固定，不推拉。\n'
                '演出：两人静定。\n'
                '1s-5s｜切至中景｜视场角63°\n'
                '摄影：35mm全画幅等效视角，f/4；前景石桩，中景艾莉娅左肩中箭，身后木轮深扎震颤的暗铁箭杆。\n'
                '运镜：固定，不推拉。\n'
                '演出：重箭擦破艾莉娅左肩粗衣留下一道焦暗撕裂布口与深褐湿渍，巨大冲击震得她单膝重砸湿泥、左肩无力下垂，沾灰粗糙左掌死撑木轮。\n'
                '→ 结束：最后一秒艾莉娅紧攥武器稳住跪姿，镜头静止。\n'
            ),
            sound='本段无对白（设计）。\n0s-1s｜艾莉娅轻声：{Hm.}\n现场声为寒风与重箭扎木闷响。NO BGM。',
        )
        self.assertEqual(contract.gore_youtube_safety_warnings(safe_clip), [])

        # Explicit R-rated exemption clears the warning cleanly.
        exempt_gore = 'R级血腥豁免：仅限非公开内部测试。\n\n```text\n' + gore_clip + '```\n'
        self.assertEqual(contract.gore_youtube_safety_warnings(exempt_gore), [])


if __name__ == '__main__':
    unittest.main()
