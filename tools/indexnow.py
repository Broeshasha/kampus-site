#!/usr/bin/env python3
"""Tell Bing, Yandex and the other IndexNow engines which pages changed (Google does not use IndexNow).

  python tools/indexnow.py <old commit> <new commit>            # what the workflow runs after a push to main
  python tools/indexnow.py <old commit> <new commit> --dry-run  # only shows the pages

The key is the name and the content of the <32 letters and digits>.txt file in this folder. It is PUBLIC by design: it
only proves that we own the site. Only pages listed in sitemap.xml are sent. Stdlib only. Exit 1 = problem.
"""
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = 'site.kampus-link.com'
SITE = f'https://{HOST}'
KEY_FILE = re.compile(r'^([0-9a-f]{32})\.txt$')
UA = {'user-agent': 'fhemt-indexnow'}


def find_key(root=ROOT):
    for f in sorted(root.glob('*.txt')):
        m = KEY_FILE.match(f.name)
        if m and f.read_text(encoding='utf-8').strip() == m.group(1):
            return m.group(1)
    raise SystemExit('indexnow: no key file')


def page_url(path):
    """index.html -> /, privacy.html -> /privacy, blog/index.html -> /blog/ (how Cloudflare serves them)."""
    if path == 'index.html' or path.endswith('/index.html'):
        return f'{SITE}/{path[:-len("index.html")]}'
    return f'{SITE}/{path[:-len(".html")]}' if path.endswith('.html') else None


def to_send(changed, sitemap, key):
    """The changed pages that are in the sitemap. The key file itself changed (first time) = every page."""
    pages = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', sitemap)
    if f'{key}.txt' in changed:
        return pages
    urls = {page_url(p) for p in changed} - {None}
    return [p for p in pages if p in urls or p.rstrip('/') in {u.rstrip('/') for u in urls}]


def wait_for_deploy(key, tries=20, pause=15):
    """The engines read the key file, so the new version must be live first."""
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{SITE}/{key}.txt', headers=UA), timeout=20) as r:
                if r.read().decode('utf-8').strip() == key:
                    return True
        except Exception:
            pass
        time.sleep(pause)
    return False


def main(argv):
    dry = '--dry-run' in argv
    args = [a for a in argv if not a.startswith('--')]
    key = find_key()
    r = subprocess.run(['git', 'diff', '--name-only', *args[:2]], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:  # first push of a branch, or a rewritten history: nothing to compare with
        print('indexnow: cannot compare the two versions, nothing sent')
        return 0
    urls = to_send(r.stdout.split('\n'), (ROOT / 'sitemap.xml').read_text(encoding='utf-8'), key)
    print(f'indexnow: {len(urls)} page(s) changed', *urls, sep='\n  ')
    if dry or not urls:
        return 0
    if not wait_for_deploy(key):
        print('indexnow: the key file is not live after 5 minutes, nothing sent')
        return 1
    time.sleep(60)  # let the new pages settle on every Cloudflare server
    body = json.dumps({'host': HOST, 'key': key, 'keyLocation': f'{SITE}/{key}.txt', 'urlList': urls}).encode()
    req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body,
                                 headers={**UA, 'content-type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    print(f'indexnow: answer {code} (200 = received, 202 = received, key check pending)')
    return 0 if code in (200, 202) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
