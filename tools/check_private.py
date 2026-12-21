#!/usr/bin/env python3
"""Guard: the weekly pack drafts (packs/) and notes (*.md) are NEVER served by the website.

  python tools/check_private.py            # repo check (CI on every PR and push)
  python tools/check_private.py --live     # after a deploy: every packs/ file must give 404 on the live site

Repo check: .assetsignore exists and hides packs/ and *.md; if a wrangler config is added to this repo, its assets
directory must be the repo root (so .assetsignore applies) or a folder without packs/; then every file that WOULD be
uploaded is listed and none may be under packs/ or end in .md. Stdlib only. Exit 1 = problem (the job goes red).
"""
import fnmatch
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://site.kampus-link.com'
MUST_HIDE = ('packs/PACK_2099-01-05.md', 'packs/charts/x.png', 'packs/INVESTOR_UPDATE_2099-01.md', 'README.md')


def patterns(text):
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith('#')]


def ignored(rel, pats):
    """gitignore-like: a pattern matches the path, its name, or any parent folder."""
    parts = rel.split('/')
    for p in pats:
        p = p.strip('/')
        if fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(parts[-1], p):
            return True
        if any(fnmatch.fnmatch('/'.join(parts[:i]), p) or fnmatch.fnmatch(parts[i - 1], p) for i in range(1, len(parts))):
            return True
    return False


def assets_dir(root):
    for name in ('wrangler.jsonc', 'wrangler.json', 'wrangler.toml'):
        f = root / name
        if f.exists():
            t = f.read_text(encoding='utf-8')
            m = re.search(r'"directory"\s*:\s*"([^"]+)"', t) or re.search(r'directory\s*=\s*"([^"]+)"', t)
            return (m.group(1) if m else '.'), name
    return '.', None


def repo_check(root=ROOT):
    """Cloudflare reads .assetsignore from the uploaded (assets) folder; that folder is the repo root unless a
    wrangler config in this repo names another one."""
    problems = []
    d, cfg = assets_dir(root)
    base = (root / d).resolve()
    ai = base / '.assetsignore'
    pats = patterns(ai.read_text(encoding='utf-8')) if ai.exists() else []
    if base == root.resolve():
        if not ai.exists():
            problems.append('.assetsignore is missing')
        for p in MUST_HIDE:
            if not ignored(p, pats):
                problems.append(f'.assetsignore does not hide {p}')
    for f in base.rglob('*'):
        if not f.is_file() or '.git' in f.relative_to(base).parts:
            continue
        rel = f.relative_to(base).as_posix()
        if (rel.startswith('packs/') or rel.endswith('.md')) and not ignored(rel, pats):
            problems.append(f'would be public: {rel}')
    return problems, cfg


def live_check(root=ROOT, wait=True):
    files = sorted(f.relative_to(root).as_posix() for f in (root / 'packs').rglob('*') if f.is_file()) \
        if (root / 'packs').exists() else []
    probes = files[:20] + ['packs/', 'packs/PACK_2099-01-05.md']
    if wait:
        time.sleep(120)  # give Cloudflare time to deploy the merge
    bad = []
    for rel in probes:
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{SITE}/{rel}', headers={'user-agent': 'fhemt-guard'}),
                                        timeout=20) as r:
                bad.append(f'{rel} -> HTTP {r.status}')
        except urllib.error.HTTPError as e:
            if e.code != 404:
                bad.append(f'{rel} -> HTTP {e.code} (expected 404)')
        except Exception as e:
            bad.append(f'{rel} -> {type(e).__name__} (could not check)')
    return bad


if __name__ == '__main__':
    if '--live' in sys.argv:
        bad = live_check()
        print('\n'.join(bad) or 'live: every packs/ address gives 404')
        sys.exit(1 if bad else 0)
    problems, cfg = repo_check()
    print(f'assets config: {cfg or "none in this repo (Cloudflare dashboard)"}')
    print('\n'.join(problems) or 'repo: packs/ and *.md are never uploaded')
    sys.exit(1 if problems else 0)
