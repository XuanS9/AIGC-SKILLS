"""Shared inventory for cross-Skill document regressions (not runtime loading evidence)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'references'
SKILL_ENTRIES = [ROOT / 'SKILL.md', *sorted((ROOT / 'skills').glob('*/SKILL.md'))]
REF_FILES = sorted(p for p in REF.rglob('*') if p.is_file())
_BY_NAME = {}
for _p in REF_FILES:
    assert _p.name not in _BY_NAME, f'duplicate reference basename: {_p.name}'
    _BY_NAME[_p.name] = _p
DOCS = [*SKILL_ENTRIES, ROOT / 'README.md', *(p for p in REF_FILES if p.suffix == '.md')]


def ref(name):
    """Resolve a reference by basename; basenames are unique across references/ subfolders."""
    return _BY_NAME[name]


def entry_link(entry, name):
    """Relative link text from a Skill entry (or doc) to a reference basename."""
    import os
    return os.path.relpath(ref(name), Path(entry).parent)


def linked_names(text, source):
    """Basenames of local markdown link targets in text, resolved relative to source."""
    import re
    names = set()
    for target in re.findall(r'\]\(([^\s)]+)\)', text):
        if re.match(r'\w+://|mailto:|#', target):
            continue
        path = (Path(source).parent / target.split('#')[0]).resolve()
        if path.is_file():
            names.add(path.name)
    return names
