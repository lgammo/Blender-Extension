import argparse
import ast
import getpass
import shutil
import subprocess
import sys
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = ROOT / "blender_llm_addon"
ARCHIVE = ROOT / "blender_llm_addon.zip"
VERSION_FILE = ADDON_DIR / "VERSION"
INIT_FILE = ADDON_DIR / "__init__.py"
VERSION_API = run_path(str(ADDON_DIR / "version.py"))
LEVELS = ("major", "minor", "patch")
BUILD_INFO_NAME = f"{ADDON_DIR.name}/BUILD_INFO"


def build_info(root=ROOT):
    """Describe the Git state that an archive is built from."""

    def git(*arguments):
        try:
            result = subprocess.run(
                ["git", *arguments], cwd=root, capture_output=True, text=True
            )
        except FileNotFoundError:
            return None
        return result.stdout.strip() if result.returncode == 0 else None

    commit = git("rev-parse", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    # The build rewrites the tracked archive, so it does not make the repo dirty.
    changes = git("status", "--porcelain", "--", ".", f":(exclude){ARCHIVE.name}")
    state = "unknown" if changes is None else "dirty" if changes else "clean"
    try:
        os_user = getpass.getuser()
    except (ImportError, KeyError, OSError):
        os_user = "unknown"
    return (
        f"commit: {commit or 'unknown'}\n"
        f"branch: {'detached' if branch == 'HEAD' else branch or 'unknown'}\n"
        f"state: {state}\n"
        f"git_user: {git('config', 'user.name') or 'unknown'}\n"
        f"os_user: {os_user}\n"
    )


def bump_version(current, target):
    """Return the version for a bump level or an explicit semantic version."""
    if target not in LEVELS:
        VERSION_API["parse_version"](target)
        return target

    major, minor, patch = VERSION_API["parse_version"](current)
    # A prerelease such as 1.3.0-rc.1 is finalized as 1.3.0 rather than skipped.
    prerelease = "-" in current.split("+")[0]
    if target == "major":
        if not prerelease or minor or patch:
            major += 1
        return f"{major}.0.0"
    if target == "minor":
        if not prerelease or patch:
            minor += 1
        return f"{major}.{minor}.0"
    if not prerelease:
        patch += 1
    return f"{major}.{minor}.{patch}"


def is_released(version):
    command = ["git", "rev-parse", "-q", "--verify", f"refs/tags/v{version}"]
    try:
        return subprocess.run(command, cwd=ROOT, capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def source_files(root=ROOT):
    """List addon files to package, leaving out anything Git ignores."""
    try:
        listing = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard",
             "--", ADDON_DIR.name],
            cwd=root, capture_output=True, encoding="utf-8",
        )
    except FileNotFoundError:
        listing = None
    if listing is None or listing.returncode != 0:
        sys.exit(
            "Error: building needs Git and a repository checkout, "
            "to keep ignored files such as secrets out of the ZIP."
        )

    paths = (root / name for name in set(listing.stdout.split("\0")) if name)
    return sorted(
        path
        for path in paths
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.suffix != ".pyc"
        and path != root / BUILD_INFO_NAME
    )


def render_bl_info_version(source, version):
    """Replace Blender's literal version tuple while preserving the other metadata."""
    tree = ast.parse(source)
    assignments = [
        node for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "bl_info"
                for target in node.targets)
    ]
    if len(assignments) != 1 or not isinstance(assignments[0].value, ast.Dict):
        raise ValueError("Expected one literal bl_info dictionary in __init__.py")
    metadata = assignments[0].value
    ast.literal_eval(metadata)
    values = [
        value for key, value in zip(metadata.keys, metadata.values)
        if isinstance(key, ast.Constant) and key.value == "version"
    ]
    if len(values) != 1:
        raise ValueError("Expected one version entry in bl_info")
    node = values[0]
    lines = source.splitlines(keepends=True)
    start = sum(len(line) for line in lines[:node.lineno - 1]) + node.col_offset
    end = sum(len(line) for line in lines[:node.end_lineno - 1]) + node.end_col_offset
    value = str(VERSION_API["parse_version"](version)).encode("ascii")
    return source[:start] + value + source[end:]


def matches_tag(version, files, root=ROOT):
    """Check that the files to be packaged are exactly the ones that were tagged."""
    tag = f"v{version}"
    tagged = subprocess.run(
        ["git", "-c", "core.quotepath=false", "ls-tree", "-r", "--name-only", tag,
         "--", ADDON_DIR.name],
        cwd=root, capture_output=True, encoding="utf-8", check=True,
    ).stdout.splitlines()
    # ls-tree catches added or removed files; diff catches edits.
    diff = subprocess.run(
        ["git", "diff", "--quiet", tag, "--", ADDON_DIR.name],
        cwd=root, capture_output=True,
    )
    names = {path.relative_to(root).as_posix() for path in files}
    return diff.returncode == 0 and names == set(tagged)


def matches_sources(archive_path, files):
    sources = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in files}
    with ZipFile(archive_path) as archive:
        return {
            name: archive.read(name)
            for name in archive.namelist()
            if name != BUILD_INFO_NAME
        } == sources


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Build blender_llm_addon-VERSION.zip and copy it to "
            "blender_llm_addon.zip. A tagged release is never changed."
        )
    )
    version_action = parser.add_mutually_exclusive_group()
    version_action.add_argument(
        "-b",
        "--bump",
        metavar="LEVEL|X.Y.Z",
        help="set VERSION before building: major, minor, patch, or an exact version",
    )
    version_action.add_argument(
        "--sync-version",
        action="store_true",
        help="synchronize Blender metadata with VERSION without building",
    )
    parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="show the version that would be built without changing any files",
    )
    args = parser.parse_args()

    current = VERSION_API["VERSION"]
    version = current
    if args.bump is not None:
        try:
            version = bump_version(current, args.bump)
        except ValueError as error:
            parser.error(str(error))

    if not ADDON_DIR.is_dir():
        raise FileNotFoundError(f"Addon source directory not found: {ADDON_DIR}")

    init_source = INIT_FILE.read_bytes()
    updated_init = render_bl_info_version(init_source, version)
    if args.sync_version:
        if args.dry_run:
            print(f"Version to sync: {version}")
        elif updated_init != init_source:
            INIT_FILE.write_bytes(updated_init)
            print(f"Synchronized Blender metadata to {version}")
        return

    files = source_files()
    if not files:
        raise FileNotFoundError(f"No addon files found in: {ADDON_DIR}")

    versioned_archive = ROOT / f"blender_llm_addon-{version}.zip"
    released = is_released(version)
    if version != current and released:
        sys.exit(f"Error: v{version} is already released; choose another version.")
    if released and updated_init != init_source:
        sys.exit(f"Error: v{version} is already released and Blender metadata is out of sync.")
    keep_existing = released and versioned_archive.exists()
    if (released and not matches_tag(version, files)) or (
        keep_existing and not matches_sources(versioned_archive, files)
    ):
        sys.exit(
            f"Error: v{version} is already released and the addon has changed. "
            "Increment blender_llm_addon/VERSION before building."
        )

    if args.dry_run:
        print(f"Current version: {current}")
        print(f"Version to build: {version}")
        print("Dry run: no files changed.")
        return

    if version != current:
        VERSION_FILE.write_bytes(f"{version}\n".encode("ascii"))
        print(f"Version changed from {current} to {version}")
        if VERSION_FILE not in files:
            files.append(VERSION_FILE)

    if updated_init != init_source:
        INIT_FILE.write_bytes(updated_init)
        print(f"Synchronized Blender metadata to {version}")

    if not keep_existing:
        info = build_info()
        with ZipFile(versioned_archive, "w", compression=ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.relative_to(ROOT).as_posix())
            archive.writestr(BUILD_INFO_NAME, info)
        print(f"Created {versioned_archive} ({len(files) + 1} files)")
        print(info, end="")

    shutil.copyfile(versioned_archive, ARCHIVE)
    print(f"Copied it to {ARCHIVE}")


if __name__ == "__main__":
    main()
