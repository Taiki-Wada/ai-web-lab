"""Offline E3-A. No external AI, credentials, git writes or publication."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LABEL = '初期設定の回収'
OPTIONS = {
    'clarify': '初期設定にかけた時間を取り戻すまで',
    'skip-explained': None,  # The calculation is already explained under details.
}


def simulate(seen, run_id, budget, reply, checkout):
    # One in-memory reservation per synthetic run. Units are fictitious.
    if run_id in seen or type(budget) is not int or budget < 1:
        raise ValueError('blocked before request')
    seen.add(run_id)
    if reply is None:
        raise TimeoutError('no response')
    if type(reply) is not str or reply not in OPTIONS:
        raise ValueError('invalid decision')
    label = OPTIONS[reply]
    if label is None:
        return 'skip'
    page = checkout / 'site/index.html'
    original = page.read_text(encoding='utf8')
    if original.count(LABEL) != 1:
        raise ValueError('unexpected baseline')
    page.write_text(original.replace(LABEL, label), encoding='utf8')
    subprocess.run(['node', '--test'], cwd=checkout, check=True, timeout=20,
                   capture_output=True)
    return 'candidate'


class Offline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ('site', 'test'):
            shutil.copytree(ROOT / name, self.root / name)
        self.seen = set()

    def attempt(self, reply, budget=1, key='once'):
        return simulate(self.seen, key, budget, reply, self.root)

    def test_candidate_and_duplicate(self):
        self.assertEqual(self.attempt('clarify'), 'candidate')
        page = self.root / 'site/index.html'
        self.assertEqual(page.read_bytes(), (ROOT / 'site/index.html').read_bytes().replace(
            LABEL.encode(), OPTIONS['clarify'].encode()))
        with self.assertRaises(ValueError):
            self.attempt('clarify')

    def test_skip(self):
        self.assertEqual(self.attempt('skip-explained'), 'skip')
        self.assertEqual((self.root / 'site/index.html').read_bytes(),
                         (ROOT / 'site/index.html').read_bytes())

    def test_reject_untrusted_payloads(self):
        for i, reply in enumerate(['', '../.github/workflows/e2.yml', 'dummy-secret',
                                   '<script>', {'choice': 'clarify', 'path': 'other'}]):
            with self.assertRaises(ValueError):
                self.attempt(reply, key=i)

    def test_budget_before_call(self):
        for value in (0, -1, None, True):
            with self.assertRaises(ValueError):
                self.attempt('clarify', value)
        self.assertFalse(self.seen)

    def test_timeout_consumes_attempt(self):
        with self.assertRaises(TimeoutError):
            self.attempt(None)
        with self.assertRaises(ValueError):
            self.attempt('clarify')

    def test_failed_checks_block_candidate(self):
        (self.root / 'site/style.css').write_bytes(b'')
        with self.assertRaises(subprocess.CalledProcessError):
            self.attempt('clarify')


if __name__ == "__main__":
    unittest.main()
