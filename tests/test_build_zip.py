import getpass
from pathlib import Path
from runpy import run_path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_zip.py"
SCRIPT_API = run_path(str(SCRIPT))
bump_version = SCRIPT_API["bump_version"]
build_info = SCRIPT_API["build_info"]
matches_tag = SCRIPT_API["matches_tag"]
source_files = SCRIPT_API["source_files"]


class SourceFilesTests(unittest.TestCase):
    def test_leaves_out_ignored_secrets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            addon = root / "blender_llm_addon"
            addon.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / ".gitignore").write_text(".env\nconfig.local.py\n")
            for name in ("module.py", ".env", "config.local.py"):
                (addon / name).write_text("x")

            self.assertEqual(source_files(root), [addon / "module.py"])


class MatchesTagTests(unittest.TestCase):
    def test_detects_edited_and_added_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*arguments):
                subprocess.run(
                    ["git", "-c", "user.name=Test", "-c", "user.email=t@example.invalid",
                     "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false",
                     *arguments],
                    cwd=root, capture_output=True, check=True,
                )

            source = root / "blender_llm_addon" / "module.py"
            source.parent.mkdir()
            source.write_text("released\n")
            git("init", "-q")
            (root / ".gitignore").write_text("*.log\n")
            git("add", "-A")
            git("commit", "-q", "-m", "base")
            git("tag", "v1.0.0")

            self.assertTrue(matches_tag("1.0.0", [source], root))
            ignored = source.with_name("debug.log")
            ignored.write_text("x")
            self.assertFalse(matches_tag("1.0.0", [source, ignored], root))
            source.write_text("changed\n")
            self.assertFalse(matches_tag("1.0.0", [source], root))


class BuildInfoTests(unittest.TestCase):
    def test_reports_commit_branch_and_state(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*arguments):
                return subprocess.run(
                    ["git", "-c", "user.name=Test", "-c", "user.email=t@example.invalid",
                     "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false",
                     *arguments],
                    cwd=root, capture_output=True, text=True, check=True,
                ).stdout.strip()

            git("init", "-q")
            git("config", "user.name", "Test Builder")
            git("checkout", "-q", "-b", "feature")
            archive = root / "blender_llm_addon.zip"
            archive.write_bytes(b"old")
            git("add", "-A")
            git("commit", "-q", "-m", "base")
            commit = git("rev-parse", "HEAD")

            archive.write_bytes(b"rebuilt")
            self.assertEqual(
                build_info(root),
                f"commit: {commit}\nbranch: feature\nstate: clean\n"
                f"git_user: Test Builder\nos_user: {getpass.getuser()}\n",
            )
            (root / "untracked").write_text("x")
            self.assertIn("state: dirty\n", build_info(root))


class BumpVersionTests(unittest.TestCase):
    def test_levels_exact_versions_and_prereleases(self):
        for current, target, expected in (
            ("1.2.3", "major", "2.0.0"),
            ("1.2.3", "minor", "1.3.0"),
            ("1.2.3", "patch", "1.2.4"),
            ("1.2.3", "0.5.0", "0.5.0"),
            ("1.3.0-rc.1", "minor", "1.3.0"),
            ("2.0.0-rc.1", "major", "2.0.0"),
            ("1.2.3+build-1", "patch", "1.2.4"),
        ):
            with self.subTest(current=current, target=target):
                self.assertEqual(bump_version(current, target), expected)

    def test_rejects_invalid_target(self):
        with self.assertRaises(ValueError):
            bump_version("1.2.3", "huge")


if __name__ == "__main__":
    unittest.main()
