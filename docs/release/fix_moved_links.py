"""Rewrite repository paths moved by the 2026-10-18 restructure.

Usage: .venv/bin/python docs/release/fix_moved_links.py [--check] FILE...

Rewrites repo-root paths (`docs/concept-lab/...`) and relative Markdown links
whose target resolves to a moved path. Frozen records (catalog JSON, manifests,
source snapshots, raw receipts) are not passed to this tool; their old paths are
mapped in docs/release/MOVED.md.
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOVES = {
    'archive/': 'docs/history/archive/',
    'docs/superpowers/': 'docs/history/agent-plans/',
    'docs/handoffs/': 'docs/research/handoffs/',
    'docs/concept-lab/': 'docs/explainer/concept-lab/',
    'docs/interactive-paper/': 'docs/explainer/interactive-paper/',
    'docs/search-explorer/': 'docs/explainer/search-explorer/',
    'media/': 'upstream/media/',
    'Learn2Design_details.pdf': 'upstream/Learn2Design_details.pdf',
    'learn2design2026_with_neurips.jpg': 'upstream/learn2design2026_with_neurips.jpg',
    'CODE_OF_CONDUCT.md': 'upstream/CODE_OF_CONDUCT.md',
    'CONTRIBUTING.md': 'upstream/CONTRIBUTING.md',
}
# Bare directory names without a trailing slash, e.g. `docs/concept-lab)`.
BARE = {k.rstrip('/'): v.rstrip('/') for k, v in MOVES.items() if k.endswith('/')}
LINK = re.compile(r'(\]\()([^)\s#]+)')


def moved(rel):
    for old, new in MOVES.items():
        if rel == old.rstrip('/') and old.endswith('/'):
            return new.rstrip('/')
        if rel.startswith(old) or rel == old:
            return new + rel[len(old):]
    return None


def fix_relative(text, old_file, new_file):
    """Re-point relative Markdown links from old_file's location to new_file's."""
    def repl(m):
        target = m.group(2)
        if '://' in target or target.startswith(('/', 'mailto:')):
            return m.group(0)
        rel = os.path.normpath(os.path.join(os.path.dirname(old_file), target))
        if rel.startswith('..'):
            return m.group(0)
        dest = moved(rel) or rel
        new = os.path.relpath(dest, os.path.dirname(new_file) or '.')
        if target.endswith('/') and not new.endswith('/'):
            new += '/'
        return m.group(1) + new if new != target else m.group(0)
    return LINK.sub(repl, text)


ROOT_PATH = re.compile(r'(?<![\w./-])(archive/(?=context-|README)|docs/superpowers/|docs/handoffs/|'
                       r'docs/concept-lab|docs/interactive-paper|docs/search-explorer|'
                       r'media/(?=voyager|uifo|UIFO|round|01_)|Learn2Design_details\.pdf|'
                       r'learn2design2026_with_neurips\.jpg)')


def fix_root(text):
    def repl(m):
        old = m.group(1)
        return MOVES.get(old) or BARE.get(old) or MOVES[old]
    return ROOT_PATH.sub(repl, text)


def main(argv):
    check = '--check' in argv
    files = [a for a in argv if a != '--check']
    changed = []
    for name in files:
        path = Path(name)
        rel = str(path.resolve().relative_to(ROOT))
        old_rel = next((o + rel[len(n):] for o, n in MOVES.items() if rel.startswith(n)), rel)
        text = path.read_text()
        new = fix_relative(text, old_rel, rel) if path.suffix == '.md' else text
        new = fix_root(new)
        if new != text:
            changed.append(name)
            if not check:
                path.write_text(new)
    print('\n'.join(changed))
    return 1 if check and changed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
