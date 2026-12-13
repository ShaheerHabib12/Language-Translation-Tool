"""The agent skill passes the packaging checks, and the zip has the layout
marketplaces expect: one folder named after the skill with SKILL.md in it."""

import importlib.util
import io
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

TOOL = Path(__file__).resolve().parent.parent / "tools" / "package_skill.py"
spec = importlib.util.spec_from_file_location("package_skill", TOOL)
package_skill = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_skill)


class PackageSkillTests(unittest.TestCase):
    def test_skill_passes_checks(self):
        self.assertEqual(package_skill.check(), [])

    def test_zip_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(package_skill, "DIST_DIR", Path(tmp)), redirect_stdout(io.StringIO()):
                self.assertEqual(package_skill.main([]), 0)
            with zipfile.ZipFile(Path(tmp) / "wayfare-translate.zip") as archive:
                names = archive.namelist()
        self.assertIn("wayfare-translate/SKILL.md", names)
        self.assertIn("wayfare-translate/scripts/translate.py", names)
        self.assertTrue(all(n.startswith("wayfare-translate/") for n in names))
        self.assertFalse(any("__pycache__" in n or n.endswith(".DS_Store") for n in names))

    def test_frontmatter_parsing(self):
        meta = package_skill.read_frontmatter("---\nname: demo-skill\ndescription: Use when testing.\n---\nbody")
        self.assertEqual(meta["name"], "demo-skill")
        with self.assertRaises(ValueError):
            package_skill.read_frontmatter("no frontmatter here")


if __name__ == "__main__":
    unittest.main()
