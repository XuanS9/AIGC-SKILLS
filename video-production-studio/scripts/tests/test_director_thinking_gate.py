"""Static wiring regressions; these do not prove runtime director judgment."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = 'directorial-shot-design.md#导演执行稿含预演校对'
OPTICS = 'higgsfield-camera.md#摄影与光学设计校对'


class DirectorThinkingGateTests(unittest.TestCase):
    def test_gate_is_connected_to_handoff_compiler_template_and_review(self):
        for name in (
            'SKILL.md',
            'references/core/studio-workflow.md',
            'references/core/load-map.md',
            'references/compiler/director-compiler.md',
            'references/compiler/template-general-director-2-5.md',
            'references/review/production-checks.md',
        ):
            with self.subTest(file=name):
                self.assertIn(GATE, (ROOT / name).read_text())
        entry = (ROOT / 'SKILL.md').read_text()
        self.assertLess(entry.index('**逐镜展开与边界：**'), entry.index('**生成适配与编译：**'))
        self.assertLess(entry.index('先核导演执行稿有效版本'), entry.index('忠实编译'))
        workflow = (ROOT / 'references/core/studio-workflow.md').read_text()
        self.assertIn('退回导演在原稿修复', workflow)
        self.assertIn('不另设前置校对阶段', workflow)

    def test_gate_has_single_owner_and_keeps_scope_and_evidence_boundaries(self):
        docs = [ROOT / 'SKILL.md', *ROOT.glob('references/**/*.md')]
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
        for name in ('SKILL.md',
                     'references/core/load-map.md',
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
        workflow = (ROOT / 'references/core/studio-workflow.md').read_text()
        for stage in ('intake', 'planning', 'assets', 'directing', 'compilation', 'review', 'delivery'):
            with self.subTest(stage=stage):
                self.assertIn(f'`{stage}`', workflow)
        for rule in ('单一交接产物', '不另设前置校对阶段', '不新增阶段、第二份预演稿或用户确认点'):
            self.assertIn(rule, workflow)
        for name in ('SKILL.md', 'README.md', 'references/core/studio-workflow.md',
                     'references/core/sample-approval.md', 'references/core/project-workspace.md',
                     'references/review/production-checks.md'):
            with self.subTest(file=name):
                self.assertIn(GATE, (ROOT / name).read_text())
        entry = (ROOT / 'SKILL.md').read_text()
        self.assertNotIn('5. **编译前校对：**', entry)
        self.assertNotIn('**接收前置校对：**', entry)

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

    def test_director_decision_flow_and_gate_integrate_reveal_timing_and_sweeping_moves(self):
        text = (ROOT / 'references/director/directorial-shot-design.md').read_text(encoding='utf-8')
        flow = text.split('## 导演决策流程\n')[1].split('## 导演执行稿（含预演校对）\n')[0]
        gate = text.split('### 编译前导演思维校对\n')[1].split('### 同一素材')[0]
        for phrase in ('信息显影策略', '先藏后开', '持续加压', '瞬息重击', '大幅主运镜', '长短镜变速呼吸'):
            with self.subTest(section='flow', phrase=phrase):
                self.assertIn(phrase, flow)
        for phrase in ('先藏后开', '大幅主运镜', '前景视差', '长短镜变速呼吸', '均匀 2–3 秒碎切'):
            with self.subTest(section='gate', phrase=phrase):
                self.assertIn(phrase, gate)

    def test_entity_state_machine_single_owner_and_wiring(self):
        anchor = 'directorial-shot-design.md#实体状态机先锁状态与能力边界再排分镜与编译'
        docs = [ROOT / 'SKILL.md', *ROOT.glob('references/**/*.md')]
        owners = [p.name for p in docs if '\n### 实体状态机（先锁状态与能力边界，再排分镜与编译）\n' in p.read_text(encoding='utf-8')]
        self.assertEqual(owners, ['directorial-shot-design.md'])
        for name in (
            'SKILL.md',
            'references/core/studio-workflow.md',
            'references/core/load-map.md',
            'references/compiler/director-compiler.md',
            'references/asset/spatial-layout.md',
            'references/director/higgsfield-acting.md',
            'references/review/production-checks.md',
        ):
            with self.subTest(file=name):
                self.assertIn(anchor, (ROOT / name).read_text(encoding='utf-8'))
        text = (ROOT / 'references/director/directorial-shot-design.md').read_text(encoding='utf-8')
        section = text.split('### 实体状态机（先锁状态与能力边界，再排分镜与编译）\n')[1].split('**内部完成顺序')[0]
        for rule in ('Allowed(S)', 'Guard', 'Render(S_current)', 'S_end', '画框几何尺度律'):
            with self.subTest(rule=rule):
                self.assertIn(rule, section)
        self.assertIn('声画解耦与靶点剪辑律', text)
        self.assertIn('画框几何尺度律', (ROOT / 'references/compiler/director-compiler.md').read_text(encoding='utf-8'))
        self.assertIn('连续同说话人正拍链', (ROOT / 'references/director/shot-rhythm.md').read_text(encoding='utf-8'))
        self.assertIn('画框几何尺度律', (ROOT / 'references/review/production-checks.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
