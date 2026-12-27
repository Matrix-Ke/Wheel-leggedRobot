"""Offline portal regression tests, independent of CadQuery and Node."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import previews


class PortalTest(unittest.TestCase):
    def test_partial_build_and_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("viewer", "src", "build/hx-oem", "fenrir"):
                (root / folder).mkdir(parents=True)
            shutil.copy(previews.ROOT / "viewer/portal.tpl", root / "viewer")
            script = shutil.copy(previews.__file__, root / "src")
            out = root / "build"
            (out / "layout.html").write_bytes(b"layout")
            (out / "hx-oem/index.html").touch()

            def check(expected_status):
                result = subprocess.run([sys.executable, script, "--check"], capture_output=True)
                self.assertEqual(result.returncode, expected_status, result.stderr)
                return (out / "index.html").read_text(encoding="utf-8")

            html = check(1)
            self.assertIn('href="layout.html"', html)
            self.assertEqual(html.count('class="missing"'), 5)
            self.assertNotIn('href="hx-fit/', html)
            self.assertNotIn('href="hx-oem/', html)
            self.assertNotIn('href="v3/', html)
            self.assertNotIn('href="../fenrir/', html)

            (out / "hx-fit").mkdir()
            (out / "v3").mkdir()
            for page in ("hx-fit/index.html", "hx-oem/index.html", "v3/index.html", "../fenrir/Fenrir.html"):
                (out / page).write_bytes(b"model")
            html = check(0)
            self.assertEqual(html.count('class="open"'), 6)
            self.assertIn('href="hx-fit/index.html"', html)
            self.assertIn('href="hx-fit/index.html#explode"', html)
            self.assertIn('href="v3/index.html"', html)
