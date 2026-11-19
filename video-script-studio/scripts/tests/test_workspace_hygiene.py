"""Workspace-policy wiring regressions; not a runtime cleanliness/semantic audit."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
OWNER = 'references/core/project-workspace.md'
ANCHOR = '#当前文件与归档纪律'


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def section():
    return read(OWNER).split('\n## 当前文件与归档纪律\n', 1)[1].split('\n## 会话开始：读取继承\n', 1)[0]


class WorkspaceHygieneTests(unittest.TestCase):
    def test_policy_has_one_owner_and_is_routed_from_entry_and_review(self):
        docs = [ROOT / 'SKILL.md', *ROOT.glob('skills/*/SKILL.md'),
                *ROOT.glob('references/**/*.md')]
        owners = [p.relative_to(ROOT).as_posix() for p in docs
                  if '\n## 当前文件与归档纪律\n' in p.read_text(encoding='utf-8')]
        self.assertEqual(owners, [OWNER])
        for name, target in (
            ('SKILL.md', OWNER + ANCHOR),
            ('README.md', OWNER + ANCHOR),
            ('references/core/studio-workflow.md', 'project-workspace.md' + ANCHOR),
            ('references/review/production-checks.md', '../core/project-workspace.md' + ANCHOR),
            ('skills/video-production-reviewer/SKILL.md', '../../' + OWNER + ANCHOR),
        ):
            with self.subTest(file=name):
                self.assertIn(target, read(name))

    def test_current_file_roles_and_no_duplicate_status_reports_are_explicit(self):
        text = section()
        for phrase in ('一项职责一个当前入口', '`README.md`', '`project.md`',
                       '每个逻辑对象仅一个活动版本', '同一对象、范围及检查类型',
                       '不反复追加完整发布说明', '不能由现有文件承担的独立职责'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)
        template = read(OWNER).split('## project.md 模板', 1)[1]
        self.assertIn('## 当前文件入口与职责', template)
        self.assertIn('不重复追加完整进度报告', template)

    def test_revision_and_archiving_preserve_real_evidence_boundaries(self):
        text = section()
        for phrase in ('先保存被修改的有效旧版', '旧报告进归档',
                       '不能只换旧哈希取得通过', '不伪造新语义审阅',
                       '不把局部通过合成全片通过', '不因清目录抹掉已知失败',
                       '不逐个小编辑新建全项目快照', '不能默认全部待生成'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)

    def test_relocation_covers_dependencies_and_migration_overwrite_guards(self):
        text = section().split('### 目录整理与路径变更', 1)[1]
        for phrase in ('先列文件与实际引用', '可恢复快照及迁移对照',
                       'README、项目记录、总表、生成映射', '脚本的读写路径',
                       '哈希/覆盖', '防覆盖保护仍有效', '放松断言',
                       '检查结果写回既有当前记录或本轮归档'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)

    def test_policy_does_not_force_a_layout_or_modify_unrelated_projects(self):
        text = section()
        for phrase in ('不规定根目录或检查文件的固定数量',
                       '只创建本次任务实际需要的文件和目录',
                       '继承用户选择', '不自动整理其他项目',
                       '素材、编号、平台绑定和既有schema保持'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)
        tree = read(OWNER).split('## 文件夹结构', 1)[1].split('```', 2)[1]
        self.assertIn('README.md', tree)
        self.assertIn('clip-1-1.txt', tree)
        self.assertNotRegex(tree, r'clip-1-1-v\d+\.txt')
        self.assertIn('按需', tree)

    def test_delivery_and_t9_check_workspace_policy_without_new_stage(self):
        workflow = read('references/core/studio-workflow.md')
        gate = workflow.split('## 整套文字交付门槛', 1)[1]
        self.assertIn('project-workspace.md' + ANCHOR, gate)
        self.assertIn('不新增无独立职责的文件', gate)
        checks = read('references/review/production-checks.md')
        t9 = next(line for line in checks.splitlines()
                  if line.startswith('| T9 格式、范围与版本 |'))
        self.assertIn('../core/project-workspace.md' + ANCHOR, t9)
        self.assertIn('证据文件不随修订增殖', checks)
        self.assertIn('路径迁移不允许放松校验', checks)
    def test_multi_episode_policy_has_one_owner_and_is_routed(self):
        anchor = '#多季多集共享与独立文件'
        docs = [ROOT / 'SKILL.md', *ROOT.glob('skills/*/SKILL.md'),
                *ROOT.glob('references/**/*.md')]
        owners = [p.relative_to(ROOT).as_posix() for p in docs
                  if '\n## 多季多集：共享与独立文件\n' in p.read_text(encoding='utf-8')]
        self.assertEqual(owners, [OWNER])
        for name, target in (
            ('README.md', OWNER + anchor),
            ('references/core/studio-workflow.md', 'project-workspace.md' + anchor),
            ('references/core/load-map.md', 'project-workspace.md' + anchor),
            ('references/asset/asset-registry.md', '../core/project-workspace.md' + anchor),
            ('skills/video-production-reviewer/SKILL.md', '../../' + OWNER + anchor),
        ):
            with self.subTest(file=name):
                self.assertIn(target, read(name))

    def test_shared_designs_and_episode_states_have_separate_authority(self):
        text = read(OWNER).split('\n## 多季多集：共享与独立文件\n', 1)[1].split('\n## 会话开始：读取继承\n', 1)[0]
        for phrase in ('系列共享、季度共享、单集独立', '最小必要共享层',
                       '只有一个权威基础身份与调用名', '不反向覆盖系列基础设计',
                       '新季外观改变不自动追改旧集', '未来使用未知不提前升级',
                       '现有项目马上迁移', '不能复制同一套详细进度'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)
        template = read(OWNER).split('## project.md 模板', 1)[1]
        self.assertIn('多季多集（适用时）', template)
        self.assertIn('共享来源与采用版本', template)

    def test_series_scope_disambiguates_local_ids_and_keeps_tool_limits(self):
        text = read(OWNER).split('\n## 多季多集：共享与独立文件\n', 1)[1].split('\n## 会话开始：读取继承\n', 1)[0]
        for phrase in ('S01E02/1-1', '不能把两集的`1-1`合并',
                       '工具的`clip_ids`仍用它支持的本集编号',
                       '一次核传入的一个总表', '不会自动沿多级共享来源解析',
                       '受控映射/快照', '不是第二套共享设计权威',
                       '不能只写“沿用共享文件/上一集”'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)

    def test_multi_episode_change_review_preserves_scope_and_approval(self):
        text = read(OWNER).split('\n## 多季多集：共享与独立文件\n', 1)[1].split('\n## 会话开始：读取继承\n', 1)[0]
        for phrase in ('共享修改追查实际使用集', '不重写所有集',
                       '不自动替换已完成集的素材/绑定', '前一相关集已确认的结尾状态',
                       '前集检查只覆盖前集', '某集文字通过不代表整季通过',
                       '不另建一套强制共享台账', '不搬动已有季/集素材'):
            with self.subTest(rule=phrase):
                self.assertIn(phrase, text)


if __name__ == '__main__':
    unittest.main()
