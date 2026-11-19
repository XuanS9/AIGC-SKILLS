"""Static wiring regressions; these do not prove runtime director judgment."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = 'directorial-shot-design.md#导演执行稿含预演校对'
OPTICS = 'higgsfield-camera.md#摄影与光学设计校对'


class DirectorThinkingGateTests(unittest.TestCase):
    def test_gate_is_connected_to_handoff_compiler_template_and_review(self):
        for name in (
            'skills/video-shot-director/SKILL.md',
            'skills/seedance-prompt-compiler/SKILL.md',
            'references/core/studio-workflow.md',
            'references/core/load-map.md',
            'references/compiler/director-compiler.md',
            'references/compiler/template-general-director-2-5.md',
            'references/review/production-checks.md',
        ):
            with self.subTest(file=name):
                self.assertIn(GATE, (ROOT / name).read_text())
        compiler = (ROOT / 'skills/seedance-prompt-compiler/SKILL.md').read_text()
        self.assertLess(compiler.index('接收导演执行稿'), compiler.index('**写正文：**'))
        spec = json.loads((ROOT / 'workflow-spec.json').read_text())
        edge = next(e for e in spec['return_edges']
                    if e['from'] == 'compilation' and e['to'] == 'directing')
        self.assertIn('director review is missing or fails', edge['when'])

    def test_gate_has_single_owner_and_keeps_scope_and_evidence_boundaries(self):
        docs = [*ROOT.glob('SKILL.md'), *ROOT.glob('skills/*/SKILL.md'),
                *ROOT.glob('references/**/*.md')]
        owners = [p.name for p in docs if '\n## 导演执行稿（含预演校对）\n' in p.read_text()]
        self.assertEqual(owners, ['directorial-shot-design.md'])
        text = (ROOT / 'references/director/directorial-shot-design.md').read_text()
        gate = text.split('## 导演执行稿（含预演校对）\n')[1].split('### 同一素材')[0]
        for rule in ('先设计 → 校对并修复 → 再写生成提示词',
                     '不新增用户审批', '不输出长篇思考过程', '局部修词',
                     '关键设计项通过', '条件性预稿', '原方案未变可引用原证据',
                     '事后反读不能替代编译前校对'):
            self.assertIn(rule, gate)
        self.assertIn(OPTICS, gate)

    def test_optics_is_routed_with_photography_defaults_and_evidence_limits(self):
        for name in ('references/core/load-map.md',
                     'skills/video-shot-director/SKILL.md',
                     'references/compiler/director-compiler.md',
                     'references/review/production-checks.md'):
            with self.subTest(file=name):
                self.assertIn(OPTICS, (ROOT / name).read_text())
        text = (ROOT / 'references/director/higgsfield-camera.md').read_text()
        optics = text.split('## 摄影与光学设计校对\n')[1].split('## 速查')[0]
        for rule in ('全片基准', '逐镜焦点与景深', '画幅/等效基准',
                     '默认明确f值', 'T值是透光标定', '透视由观察位置决定',
                     '关键听者反馈', '未生成', '生成层同时保留规格'):
            self.assertIn(rule, optics)
        template = (ROOT / 'references/compiler/template-general-director-2-5.md').read_text()
        self.assertIn('摄影与光学：<', template)
        self.assertIn('稿内预演与定稿：<', template)

    def test_unified_draft_does_not_add_a_stage_approval_or_second_artifact(self):
        spec = json.loads((ROOT / 'workflow-spec.json').read_text())
        self.assertEqual([s['id'] for s in spec['stages']],
                         ['intake', 'planning', 'assets', 'directing', 'compilation', 'review', 'delivery'])
        self.assertEqual(spec['batch_loop']['stages'], ['assets', 'directing', 'compilation'])
        self.assertIn('no additional stage or user approval', spec['batch_loop']['note'])
        for name in ('SKILL.md', 'README.md', 'references/core/studio-workflow.md',
                     'references/core/sample-approval.md', 'references/core/project-workspace.md',
                     'skills/video-production-reviewer/SKILL.md'):
            with self.subTest(file=name):
                self.assertIn(GATE, (ROOT / name).read_text())
        director = (ROOT / 'skills/video-shot-director/SKILL.md').read_text()
        self.assertIn('单一交接产物', director)
        self.assertNotIn('5. **编译前校对：**', director)
        compiler = (ROOT / 'skills/seedance-prompt-compiler/SKILL.md').read_text()
        self.assertNotIn('**接收前置校对：**', compiler)
        self.assertIn('不另设前置校对阶段', compiler)

    def test_draft_definition_keeps_rehearsal_and_version_change_boundaries(self):
        text = (ROOT / 'references/director/directorial-shot-design.md').read_text()
        section = text.split('## 导演执行稿（含预演校对）\n')[1].split('### 编译前导演思维校对')[0]
        for rule in ('剧本 → 导演执行稿（含预演校对）→ 视频提示词',
                     '设计 → 文字预演检查 → 修复 → 定稿',
                     '预演校对是导演稿的完成标准', '不强制新增“导演稿”文件',
                     '不等于永久冻结', '不等于用户已确认或已生成',
                     '不是实际排演', '仅重校受影响镜段与接缝',
                     '本场变化与主次', '逐镜起止与切留理由', '刺激→行动→反馈→主体接续'):
            with self.subTest(rule=rule):
                self.assertIn(rule, section)
        self.assertIn('\n### 编译前导演思维校对\n', text)  # old external anchor remains valid



if __name__ == '__main__':
    unittest.main()
