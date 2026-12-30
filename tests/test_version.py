from pathlib import Path
from runpy import run_path
import unittest


VERSION_MODULE = Path(__file__).resolve().parents[1] / "blender_llm_addon" / "version.py"
VERSION_API = run_path(str(VERSION_MODULE))


class SemanticVersionTests(unittest.TestCase):
    def test_parses_core_version_and_semver_suffixes(self):
        self.assertEqual(VERSION_API["parse_version"]("1.2.3-rc.1+build.5"), (1, 2, 3))

    def test_rejects_invalid_semver_values(self):
        for version in ("01.2.3", "1.2", "1.2.3-01"):
            with self.subTest(version=version):
                with self.assertRaises(ValueError):
                    VERSION_API["parse_version"](version)


if __name__ == "__main__":
    unittest.main()
