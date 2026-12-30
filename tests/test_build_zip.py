import ast
import getpass
from pathlib import Path
from runpy import run_path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_zip.py"
SCRIPT_API = run_path(str(SCRIPT))
bump_version = SCRIPT_API["bump_version"]
build_info = SCRIPT_API["build_info"]
matches_tag = SCRIPT_API["matches_tag"]
source_files = SCRIPT_API["source_files"]
render_bl_info_version = SCRIPT_API["render_bl_info_version"]


def read_bl_info(source):
    tree = ast.parse(source)
    assignment = next(
        node for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "bl_info"
                for target in node.targets)
    )
    return ast.literal_eval(assignment.value)


class BlenderMetadataTests(unittest.TestCase):
    def test_metadata_is_literal_and_matches_version(self):
        root = SCRIPT.parent.parent
        source = (root / "blender_llm_addon" / "__init__.py").read_bytes()
        version = (root / "blender_llm_addon" / "VERSION").read_text().strip()
        self.assertEqual(read_bl_info(source)["version"], SCRIPT_API["VERSION_API"]["parse_version"](version))

    def test_build_bump_updates_metadata_and_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = SCRIPT.parent.parent
            shutil.copytree(original / "scripts", root / "scripts")
            shutil.copytree(
                original / "blender_llm_addon", root / "blender_llm_addon",
                ignore=shutil.ignore_patterns("__pycache__", "BUILD_INFO"),
            )
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            initial = (root / "blender_llm_addon" / "VERSION").read_text().strip()
            expected = bump_version(initial, "patch")
            command = [sys.executable, str(root / "scripts" / "build_zip.py"),
                       "--bump", "patch"]
            subprocess.run(command + ["--dry-run"], cwd=root, check=True, capture_output=True)
            self.assertEqual((root / "blender_llm_addon" / "VERSION").read_text().strip(), initial)
            subprocess.run(command, cwd=root, check=True, capture_output=True)
            self.assertEqual((root / "blender_llm_addon" / "VERSION").read_text().strip(), expected)
            with ZipFile(root / "blender_llm_addon.zip") as archive:
                metadata = read_bl_info(archive.read("blender_llm_addon/__init__.py"))
                self.assertEqual(metadata["version"], SCRIPT_API["VERSION_API"]["parse_version"](expected))
                self.assertEqual(archive.read("blender_llm_addon/VERSION").decode().strip(), expected)

    def test_sync_preserves_non_ascii_and_prerelease_metadata(self):
        source = '# café\nbl_info = {"version": (0, 0, 1), "name": "café"}\n'.encode()
        updated = render_bl_info_version(source, "1.2.3-rc.1")
        self.assertEqual(read_bl_info(updated), {"version": (1, 2, 3), "name": "café"})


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
            (addon / "BUILD_INFO").write_text("existing local file")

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
