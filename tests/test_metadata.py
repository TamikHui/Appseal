"""Project metadata stays consistent: the version in the code, meson.build and the metainfo, and the icons."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import appseal_paths as paths  # noqa: E402

ICON_NAME = f"{paths.APP_ID}-symbolic.svg"


class MetadataTests(unittest.TestCase):
    def test_version_in_code_matches_meson_build(self):
        meson = (ROOT / "meson.build").read_text(encoding="utf-8")
        self.assertEqual(re.search(r"version:\s*'([^']+)'", meson).group(1), paths.APP_VERSION)

    def test_latest_metainfo_release_is_the_current_version(self):
        text = (ROOT / "data" / f"{paths.APP_ID}.metainfo.xml.in").read_text(encoding="utf-8")
        first = re.search(r'<release version="([^"]+)"', text).group(1)
        self.assertEqual(first, paths.APP_VERSION)

    def test_changelog_lists_the_current_version(self):
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## [{paths.APP_VERSION}]", changelog)

    def test_symbolic_icon_exists_and_is_installed(self):
        icon = ROOT / "data" / "icons" / "hicolor" / "symbolic" / "apps" / ICON_NAME
        self.assertTrue(icon.is_file())
        self.assertIn('viewBox="0 0 16 16"', icon.read_text(encoding="utf-8"))
        build = (ROOT / "data" / "meson.build").read_text(encoding="utf-8")
        self.assertIn(ICON_NAME, build)

    def test_new_source_modules_are_installed(self):
        listed = (ROOT / "src" / "meson.build").read_text(encoding="utf-8")
        for module in (ROOT / "src").glob("*.py"):
            if module.name != "appseal.py":
                self.assertIn(f"'{module.name}'", listed, f"{module.name} is not installed by meson")


if __name__ == "__main__":
    unittest.main()
