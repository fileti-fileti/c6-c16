"""Smoke test of src/rdf/plot_figS1.py on a synthetic tree; skipped without matplotlib.

Run: /home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/rdf -p 'test_*.py'
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_figS1 as F  # noqa: E402
import test_rdf as T  # noqa: E402

try:
    import matplotlib  # noqa: F401
    HAVE_MPL = True
except ImportError:
    HAVE_MPL = False


class TestFigS1(unittest.TestCase):
    def test_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            T.make_tree(tmp, T.TestAnalyse.heights)
            checks, curves = F.load(tmp)
        self.assertEqual(len(checks), 30)
        self.assertTrue(all(c.endswith(": ok") for c in checks), checks)
        self.assertEqual(sorted({k[1] for k in curves}), ["0.2", "0.4", "0.8"])
        r, g = curves["298K", "0.2", "C1"]
        self.assertEqual((len(r), r[100], g[100]), (300, 0.5, 1.3))

    @unittest.skipUnless(HAVE_MPL, "matplotlib not available")
    def test_plot_writes_three_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            T.make_tree(tmp, T.TestAnalyse.heights)
            _, curves = F.load(tmp)
            out = os.path.join(tmp, "out")
            os.makedirs(out)
            paths = F.plot(curves, out)
            self.assertEqual([os.path.basename(p) for p in paths],
                             ["figS1.svg", "figS1.pdf", "figS1.png"])
            self.assertTrue(all(os.path.getsize(p) > 0 for p in paths))


if __name__ == "__main__":
    unittest.main()
