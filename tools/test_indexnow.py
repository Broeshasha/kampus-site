import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indexnow as I  # noqa: E402

MAP = ''.join(f'<url><loc>{I.SITE}{p}</loc></url>' for p in ('/', '/privacy', '/blog/', '/blog/a-page'))


class IndexNow(unittest.TestCase):
    def test_real_key_file(self):
        self.assertRegex(I.find_key(), r'^[0-9a-f]{32}$')

    def test_changed_pages_only(self):
        got = I.to_send(['privacy.html', 'blog/index.html', 'styles.css', 'packs/x.md', 'secret.html'], MAP, 'k')
        self.assertEqual(got, [f'{I.SITE}/privacy', f'{I.SITE}/blog/'])
        self.assertEqual(I.to_send(['blog/a-page/index.html', 'index.html'], MAP, 'k'), [f'{I.SITE}/', f'{I.SITE}/blog/a-page'])
        self.assertEqual(I.to_send(['robots.txt'], MAP, 'k'), [])

    def test_first_time_sends_every_page(self):
        self.assertEqual(len(I.to_send(['k.txt'], MAP, 'k')), 4)


if __name__ == '__main__':
    unittest.main()
