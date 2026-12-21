"""python -m unittest discover -s tools -p "test_*.py" """
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_private as C  # noqa: E402


def site(files, assetsignore=None, wrangler=None):
    d = Path(tempfile.mkdtemp())
    for f in files:
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        (d / f).write_text('x', encoding='utf-8')
    if assetsignore is not None:
        (d / '.assetsignore').write_text(assetsignore, encoding='utf-8')
    if wrangler:
        (d / 'wrangler.jsonc').write_text(wrangler, encoding='utf-8')
    return d


class Guard(unittest.TestCase):
    def test_this_repo_is_safe(self):
        self.assertEqual(C.repo_check()[0], [])

    def test_missing_assetsignore_fails(self):
        probs, _ = C.repo_check(site(['index.html', 'packs/PACK_2026-12-21.md']))
        self.assertTrue(any('missing' in p for p in probs))
        self.assertTrue(any('packs/PACK_2026-12-21.md' in p for p in probs))

    def test_assetsignore_without_packs_fails(self):
        probs, _ = C.repo_check(site(['index.html', 'packs/charts/w.png'], '*.md\n'))
        self.assertTrue(any('packs/charts/w.png' in p for p in probs))

    def test_good_assetsignore_passes(self):
        self.assertEqual(C.repo_check(site(['index.html', 'packs/PACK_x.md', 'packs/charts/w.png', 'blog/a/index.html'],
                                           'packs\n*.md\n'))[0], [])

    def test_wrangler_with_other_folder(self):
        d = site(['public/index.html', 'packs/PACK_x.md'], None, '{"assets": {"directory": "./public"}}')
        self.assertEqual(C.repo_check(d)[0], [])  # packs/ is outside the uploaded folder
        d = site(['public/index.html', 'public/packs/PACK_x.md'], None, '{"assets": {"directory": "./public"}}')
        self.assertTrue(C.repo_check(d)[0])


if __name__ == '__main__':
    unittest.main()
