"""Evidence validation regressions; these never score acting or visible emotions."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import proofread_manifest as proof
from studio_fixtures import KEY, fenced

TEXT = fenced()


def evidence(quote, assessment):
    return dict(evidence=quote, assessment=assessment)


def fixture():
    # Explicitly authored judgements, not copied action text labelled as "passed".
    rows = [dict(
        shot_id=1, status='reviewed', findings=[],
        view=evidence('柜台横在画面中部，她站在画面左，对方站在画面右。', '柜台界定双方位置，递物始终发生在近区。'),
        trigger=evidence('她右手捏住钥匙环', '开始时钥匙归属明确，递还延续当前任务。'),
        performance=evidence('她目光落在钥匙上，嘴唇抿紧。', '中景能读抿嘴状态，手仍勾环体现尚未完全放手。'),
        response=dict(not_applicable='本镜对方尚未伸手，接物反应由下一镜双方手部承担。'),
        end_state=evidence('钥匙仍在她指间。', '切前归属未改变，后镜必须从未松指接入。'),
        readability=evidence('侧面中景', '脸和递物在同一近区，不要求在远景辨认指尖。'),
        timing=evidence('0s-2.5s', '仅一次伸手到柜台中部，表情保持与伸手并行。'),
        decision='保留：交代她仍勾住钥匙，下一镜接手才改变物件归属。'), dict(
        shot_id=2, status='reviewed', findings=[],
        view=evidence('两只手从画面左右进入。', '画幅裁去脸，集中接触与归属变化。'),
        trigger=evidence('对方手掌托住钥匙', '托住形成她松指的实际刺激，不让钥匙悬空。'),
        performance=dict(not_applicable='双手特写不显示脸；以指尖发抖和随后收拢延续人物状态。'),
        response=evidence('她才松开手指。', '接者先托，递者才放手，双方行为形成实际反馈。'),
        end_state=evidence('钥匙在对方掌心。', '物件转移完成，右手已退回柜台外。'),
        readability=evidence('切至双手近景', '接物的关键接点可见，不补画外脸部表情。'),
        timing=evidence('2.5s-5s', '托接和松手同窗相继，末留收回状态，不重演伸手。'),
        decision='保留：前镜未松指，本镜由承托引发松指，完成一次递还。')]
    units = proof.units_for(TEXT, 'clip')
    return dict(unit_kind='clip', coverage_mode='complete', expected_units=['1-1'],
                file_sha256=proof.digest(TEXT), reviews={'1-1': dict(status='reviewed',
                    summary='一次递还完成，手部镜免面部演出判断。', findings=[],
                    sha256=proof.digest(units['1-1']), shot_reviews=rows)})


class ShotReviewEvidenceTests(unittest.TestCase):
    def run_case(self, data, text=TEXT, strict=True):
        with tempfile.TemporaryDirectory() as td:
            prompt = Path(td) / 'prompt.md'; manifest = Path(td) / 'review.json'
            prompt.write_text(text); manifest.write_text(json.dumps(data))
            return proof.validate(prompt, manifest, require_shot_reviews=strict)

    def test_authored_evidence_and_hand_insert_exception_pass(self):
        self.assertEqual(self.run_case(fixture()), [])

    def test_legacy_coverage_is_compatible_but_cannot_claim_strict_review(self):
        data = fixture(); del data['reviews']['1-1']['shot_reviews']
        self.assertEqual(self.run_case(data, strict=False), [])
        self.assertTrue(any('shot_reviews' in e for e in self.run_case(data)))

    def test_missing_duplicate_and_unknown_shot_fail(self):
        for change in ('missing', 'duplicate', 'unknown'):
            data = fixture(); rows = data['reviews']['1-1']['shot_reviews']
            if change == 'missing': rows.pop()
            elif change == 'duplicate': rows.append(copy.deepcopy(rows[0]))
            else: rows[1]['shot_id'] = 3
            with self.subTest(change=change): self.assertTrue(self.run_case(data))

    def test_quote_from_other_shot_or_hallucinated_face_fails(self):
        for quote in ('她才松开手指。', '她的眼泪滴在手上。'):
            data = fixture(); data['reviews']['1-1']['shot_reviews'][0]['performance']['evidence'] = quote
            with self.subTest(quote=quote):
                self.assertTrue(any('引文不在本镜' in e for e in self.run_case(data)))

    def test_missing_performance_or_unresolved_findings_fail(self):
        for change in ('performance', 'findings', 'decision', 'assessment'):
            data = fixture(); row = data['reviews']['1-1']['shot_reviews'][0]
            if change == 'performance': del row['performance']
            elif change == 'findings': row['findings'] = ['受缚者脸部反应缺失，尚未修复']
            elif change == 'decision': row['decision'] = ''
            else: row['readability']['assessment'] = ''
            with self.subTest(change=change): self.assertTrue(self.run_case(data))

    def test_not_applicable_does_not_bypass_view_readability_or_timing(self):
        for field in ('view', 'readability', 'timing', 'end_state'):
            data = fixture(); data['reviews']['1-1']['shot_reviews'][0][field] = dict(not_applicable='略')
            with self.subTest(field=field): self.assertTrue(self.run_case(data))

    def test_continuation_is_one_shot_and_requires_one_review(self):
        text = TEXT.replace('切至双手近景', '双手近景')
        data = fixture(); data['file_sha256'] = proof.digest(text)
        data['reviews']['1-1']['sha256'] = proof.digest(proof.units_for(text, 'clip')['1-1'])
        self.assertTrue(self.run_case(data, text))
        data['reviews']['1-1']['shot_reviews'].pop()
        self.assertEqual(self.run_case(data, text), [])

    def test_scoped_review_does_not_require_untouched_clip(self):
        text = TEXT + fenced(name='1-2')
        data = fixture(); data.update(coverage_mode='scoped', scope='只改1-1',
            file_sha256=proof.digest(text), scope_file_sha256=proof.digest(text))
        self.assertEqual(self.run_case(data, text), [])

    def test_cli_missing_evidence_fails_and_never_prints_pass(self):
        data = fixture(); data['reviews']['1-1']['shot_reviews'].pop()
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'p.md'; m=Path(td)/'m.json'; p.write_text(TEXT); m.write_text(json.dumps(data))
            run=subprocess.run([sys.executable,str(ROOT/'scripts/proofread_manifest.py'),
                '--prompt',str(p),'--manifest',str(m),'--require-shot-reviews'],capture_output=True,text=True)
            self.assertEqual(run.returncode,1); self.assertNotIn('PASS:',run.stdout)


if __name__ == '__main__': unittest.main()
