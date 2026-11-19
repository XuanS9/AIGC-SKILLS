"""Cross-file consistency: no doc may teach a rule the contract has replaced.

A conflict between two modules is the failure that phrase-locked tests miss:
each file can contain its own expected sentence while another file still
teaches the opposite. These tests scan every doc for the replaced patterns,
check that the removed modules stay unreferenced, and check that each core
rule has one owning section that the entry links to.
"""
from pathlib import Path
import json
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT / 'scripts'))
from studio_documents import DOCS, SKILL_ENTRIES, REF, REF_FILES, ref, entry_link

# Seedance 2.0 / upstream history that is loaded only for 2.0 work or as a
# labelled historical source. Replaced studio rules may be quoted there.
HISTORY = {'higgsfield-seedance.md', 'higgsfield-seedance-engine-rules.md',
           'higgsfield-seedance-failure-modes.md', 'higgsfield-seedance-hell-grind.md',
           'higgsfield-seedance-production-patterns.md', 'higgsfield-seedance-vfx.md',
           'higgsfield-seedance-vfx-dialogue-timing.md', 'production-benchmarks.md',
           'higgsfield-shotlist-director-historical-calibration.md', 'seedance-bilingual-json.md'}
# English upstream templates whose skeletons are Higgsfield's original form;
# each opens with a "Studio form" note pointing to the Chinese contract.
UPSTREAM_TEMPLATES = {'template-omni-reference-2-5.md', 'higgsfield-seedance-2-5-mode-playbooks.md'}

REMOVED_MODULES = [
    'higgsfield-soul', 'higgsfield-cinema', 'higgsfield-canvas', 'higgsfield-vibe-motion',
    'higgsfield-apps', 'higgsfield-assist', 'photodump-presets', 'higgsfield-mixed-media',
    'higgsfield-moodboard', 'higgsfield-motion', 'higgsfield-workspaces', 'higgsfield-stack',
    'higgsfield-seedance-vfx-first-frame', 'higgsfield-models-models-deep-reference',
    'higgsfield-recipes', 'prompt-examples', 'higgsfield-pipeline',
    'template-full-performance-example-legacy-xianxia', 'directing-workflow',
]

# Replaced rules: (description, pattern, files allowed to mention it).
REPLACED = [
    ('per-shot mandatory end-state lines (now: required at Clip tail only)',
     r'每段 `→ 结束：`|每段以 `→ 结束：` 收尾|每段一个结束状态|每段 → 结束', set()),
    ('dialogue as a per-segment 对白： line (now timed lines in [声音])',
     r'当段\s*`?对白|`对白：`\s*行|^\s*对白\s*[:：]', set()),
    ('dialogue tagged by stage (now timed lines)', r'tagged by stage|Stage \d+: speaker', set()),
    ('dialogue in an English [Audio] block', r'go(?:es)? in `\[Audio\]`', set()),
    ('the positioning hm written as Chinese 嗯', r'“嗯”', set()),
    ('a blanket 1,800-character cap', r'1[,，]?800', HISTORY | {'production-checks.md', 'higgsfield-shotlist-director.md'}),
    ('four-section headings', r'【参考素材职责】|【一句话概述】|【全局补充】|Four-section', set()),
    ('a fixed 3-second shot cap', r'常规单镜不超过3秒|默认3秒镜长上限', set()),
    ('a voice-description ban', r'不输出音色描述|不附音色描述|不输出固定音色|Do not output fixed timbre', set()),
    ('a default live-action look', r'默认电影级写实质感', set()),
    ('old seven-section delivery', r"seven-section|七段式|七栏交付", set()),
    ('stale 2.5 720p ceiling', r'2\.5 caps at 720p|capped at 720p|2\.5 has no 1080p', set()),
    ('omni_reference with no reference', r'even with one or no attached references', set()),
    ('@ asset lines keeping full introductions (now: @ means established, no restatement)',
     r'介绍/本段状态/参考用途|介绍保留|保留原有介绍|不退化成裸名单|两人以上写每人身高', set()),
    ('voice written into [角色] for @ assets (now: carried by the asset)',
     r'音色描述写在 `\[角色\]`|可在\[角色\]等状态块中写给|音色描述可写入|声音在该角色的 \[角色\]|视频稿可以在 \[角色\]等状态块里引用|该资产行保留介绍', set()),
    ('off-screen eye contact in a single shot', r'抬眼看向画面左侧的林岚|目光停在林岚脸上', set()),
]


def lines(path):
    return path.read_text(encoding='utf-8').splitlines()


class NoReplacedRuleTests(unittest.TestCase):
    def test_replaced_rules_do_not_come_back(self):
        for description, pattern, allowed in REPLACED:
            regex = re.compile(pattern)
            for path in DOCS:
                if path.name in allowed:
                    continue
                for number, line in enumerate(lines(path), 1):
                    if regex.search(line):
                        with self.subTest(rule=description, file=path.name, line=number):
                            self.fail(line[:160])

    def test_english_upstream_templates_point_to_the_studio_form(self):
        for name in UPSTREAM_TEMPLATES:
            with self.subTest(file=name):
                self.assertIn('Studio form', ref(name).read_text(encoding='utf-8')[:600])

    def test_removed_modules_stay_removed_and_unreferenced(self):
        pattern = re.compile(r'\b(' + '|'.join(map(re.escape, REMOVED_MODULES)) + r')\b')
        for name in REMOVED_MODULES:
            self.assertFalse(any(p.stem == name for p in REF_FILES), name)
        for path in [*DOCS, *sorted((ROOT / 'scripts').rglob('*.py'))]:
            if path.name == Path(__file__).name:
                continue
            for number, line in enumerate(lines(path), 1):
                if pattern.search(line):
                    with self.subTest(file=path.name, line=number):
                        self.fail(line[:160])


class SingleOwnerTests(unittest.TestCase):
    # Core rule → (owning file, heading). The entry must link to the owner.
    OWNERS = {
        'Clip 边界与定位秒': ('narrative-planning.md', 'Clip 边界隔离（强制）'),
        '30 秒上限': ('narrative-planning.md', '单个Clip的30秒硬上限与超量处理'),
        '多线叙事': ('narrative-planning.md', '多线叙事与交叉剪辑'),
        '固定资产入口': ('template-general-director-2-5.md', '固定资产入口'),
        '块结构逐项写法': ('template-general-director-2-5.md', '1. 块结构（Higgsfield / Dreamina Seedance 2.5 标准）'),
        '一次交付': ('template-general-director-2-5.md', '1.5 一次交付：导演方案＋提示词＋生成风险'),
        '资产建立门槛': ('asset-registry.md', '资产建立门槛：按独立视频提示词计数'),
        '纯环境场景图': ('spatial-layout.md', '场景资产内容边界'),
        '进出门方向': ('spatial-layout.md', '3.2 进出门：门槛方向锁定'),
        '修改后复查': ('production-checks.md', '修改后标准复查闭环'),
        '统一验收': ('production-checks.md', '统一调用与验收总表'),
        '导演决策': ('directorial-shot-design.md', '导演决策流程'),
        '听者与旁观者互动': ('higgsfield-acting.md', '双人和多人互动闭环'),
        '全片风格短句': ('higgsfield-style.md', '全片风格短句'),
        '资产先定画风': ('higgsfield-style.md', '资产图先定画风与细节'),
        '剧本驱动资产设计': ('asset-design-basis.md', '剧本到设计的最小闭环'),
        '造型辨识度与身材': ('asset-design-basis.md', '造型辨识度与身材设计'),
    }

    # The split moves routing to a named specialist, not back into the orchestrator.
    # Keep every original semantic heading and require an explicit link from its
    # responsible entry; the bundle graph test additionally proves root reachability.
    ENTRY_OWNERS = {
        'Clip 边界与定位秒': 'video-shot-director',
        '30 秒上限': 'video-shot-director',
        '多线叙事': 'video-shot-director',
        '固定资产入口': 'seedance-prompt-compiler',
        '块结构逐项写法': 'seedance-prompt-compiler',
        '一次交付': 'seedance-prompt-compiler',
        '资产建立门槛': 'video-asset-designer',
        '纯环境场景图': 'video-asset-designer',
        '进出门方向': 'video-shot-director',
        '修改后复查': 'video-production-reviewer',
        '统一验收': 'video-production-reviewer',
        '导演决策': 'video-shot-director',
        '听者与旁观者互动': 'video-shot-director',
        '全片风格短句': 'video-asset-designer',
        '资产先定画风': 'video-asset-designer',
        '剧本驱动资产设计': 'video-asset-designer',
        '造型辨识度与身材': 'video-asset-designer',
    }

    def test_each_rule_has_one_owning_heading_linked_from_responsible_skill(self):
        self.assertEqual(set(self.OWNERS), set(self.ENTRY_OWNERS))
        root_entry = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        for rule, (name, heading) in self.OWNERS.items():
            with self.subTest(rule=rule):
                text = ref(name).read_text(encoding='utf-8')
                self.assertEqual(len(re.findall(rf'(?m)^#{{2,4}} {re.escape(heading)}$', text)), 1)
                slug = re.sub(r'[^\w\- ]', '', heading).lower().replace(' ', '-')
                specialist = f'skills/{self.ENTRY_OWNERS[rule]}/SKILL.md'
                self.assertIn(f']({specialist})', root_entry)
                entry = (ROOT / specialist).read_text(encoding='utf-8')
                self.assertIn(f'{entry_link(ROOT / specialist, name)}#{slug}', entry)

    def test_entry_is_a_short_router(self):
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertLess(len(text.encode('utf-8')), 8000)
        description = re.search(r'^description: (.+)$', text, re.M).group(1)
        self.assertLess(len(description), 220)
        # Detail that belongs to an owner is linked, not restated in the entry.
        for detail in ('浅暖白灰', '≤8个英文词', '空舱壳体', '类型_中文名_v01', 'source_image_id'):
            self.assertNotIn(detail, text)
        # Every script named in the entry exists.
        for script in set(re.findall(r'scripts/(\w+\.py)', text)):
            self.assertTrue((ROOT / 'scripts' / script).is_file(), script)


class LinkIntegrityTests(unittest.TestCase):
    def slugs(self, path):
        heads = re.findall(r'^#{1,6}\s+(.+)$', path.read_text(encoding='utf-8'), re.M)
        return {re.sub(r'[^\w\- ]', '', re.sub(r'[*`]', '', h)).lower().replace(' ', '-') for h in heads}

    def test_markdown_links_and_anchors_resolve(self):
        for path in DOCS:
            text = path.read_text(encoding='utf-8')
            self.assertEqual(len(re.findall(r'^```', text, re.M)) % 2, 0, path.name)
            for target in re.findall(r'\[[^\]\n]*\]\(([^\s)]+)\)', text):
                url = unquote(target)
                if re.match(r'\w+://|mailto:', url):
                    continue
                name, _, fragment = url.partition('#')
                destination = path.parent / name if name else path
                with self.subTest(file=path.name, link=url):
                    self.assertTrue(destination.is_file())
                    if fragment and destination.suffix == '.md':
                        self.assertIn(fragment, self.slugs(destination))

    def test_backtick_file_mentions_exist(self):
        known = {p.name for p in REF_FILES} | {p.name for p in ROOT.iterdir() if p.is_file()} | {'SKILL.md'}
        project_files = {'project.md', 'asset-registry.json'}  # user workspace files
        for path in DOCS:
            for name in re.findall(r'`(?:\.\./)?([\w.-]+\.(?:md|json))`', path.read_text(encoding='utf-8')):
                if name in project_files or name.startswith(('models_explore', 'test_')):
                    continue
                with self.subTest(file=path.name, mention=name):
                    self.assertIn(name, known)

    def test_json_examples_parse(self):
        import project_data_lint as project
        for path in DOCS:
            for block in re.findall(r'```json\n(.*?)\n```', path.read_text(encoding='utf-8'), re.S):
                with self.subTest(file=path.name, start=block[:30]):
                    try:
                        data = json.loads(block)
                    except json.JSONDecodeError:
                        if path.name in HISTORY | UPSTREAM_TEMPLATES or '<' in block or '...' in block or '…' in block:
                            continue
                        raise
                    if isinstance(data, dict) and 'video_delivery' in data and 'assets' in data:
                        self.assertEqual(project.validate_data(data)[0], [])

class TemplateStudioFormTests(unittest.TestCase):
    def test_non_block_templates_declare_studio_form(self):
        for p in REF_FILES:
            if p.suffix != '.md' or p.parent.name not in ('genre', 'technique'):
                continue
            text = p.read_text(encoding='utf-8')
            if re.search(r'^\[具体情节\]', text, re.M):
                continue
            with self.subTest(file=p.name):
                self.assertIn('本页示例是题材/技法写法参考', text[:800])
                self.assertIn('video-prompt-contract.md', text[:800])

class VideoFormatSingleOwnerTests(unittest.TestCase):
    """Block order and the dialogue-line pattern are spelled out only by their owners."""
    OWNERS = {'video-prompt-contract.md', 'template-general-director-2-5.md'}

    def test_format_rules_are_linked_not_restated(self):
        chain = re.compile(r'\[参考资产\]`?\s*→\s*`?\[角色\]')
        dialogue = re.compile(r'起s-止s｜说话人')
        for path in DOCS:
            if path.name in self.OWNERS | HISTORY | UPSTREAM_TEMPLATES:
                continue
            prose = re.sub(r'```.*?```', '', path.read_text(encoding='utf-8'), flags=re.S)
            with self.subTest(file=path.name):
                self.assertIsNone(chain.search(prose))
                self.assertIsNone(dialogue.search(prose))


if __name__ == '__main__':
    unittest.main()
