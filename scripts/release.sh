#!/usr/bin/env bash
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: bash scripts/release.sh [--bump major|minor|patch | --no-bump]

Optionally bumps the version, builds the ZIPs, commits, and creates an
annotated vX.Y.Z tag. Nothing is pushed.

Without options, the script asks whether to bump and by how much.

  -b, --bump LEVEL   Bump the major, minor, or patch version
  -n, --no-bump      Release the version already in blender_llm_addon/VERSION
  -h, --help         Show this help
EOF
}

die() {
    echo "Error: $*" >&2
    exit 1
}

check_level() {
    case "$1" in
        major|minor|patch) ;;
        *) die "bump level must be major, minor, or patch (got '$1')" ;;
    esac
}

level=""
while [ $# -gt 0 ]; do
    case "$1" in
        -b|--bump|--bump=*)
            [ -z "$level" ] || die "choose only one of --bump or --no-bump"
            if [ "${1#--bump=}" != "$1" ]; then
                level="${1#--bump=}"
            else
                [ $# -ge 2 ] || die "$1 requires a level"
                level="$2"
                shift
            fi
            check_level "$level"
            ;;
        -n|--no-bump)
            [ -z "$level" ] || die "choose only one of --bump or --no-bump"
            level=none
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            usage >&2
            die "unknown argument: $1"
            ;;
    esac
    shift
done

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$SCRIPT_DIR/.."

VERSION_FILE=blender_llm_addon/VERSION
INIT_FILE=blender_llm_addon/__init__.py
ARCHIVE=blender_llm_addon.zip

[ -f "$VERSION_FILE" ] || die "$VERSION_FILE not found"
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "not a git repository"
# The tag must match the source that goes into the ZIP.
changes="$(git status --porcelain)"
[ -z "$changes" ] || die "commit or stash your changes first:
$changes"
git var GIT_COMMITTER_IDENT >/dev/null 2>&1 ||
    die "git user.name and user.email are not configured for this shell"

current="$(tr -d '[:space:]' < "$VERSION_FILE")"

if [ -z "$level" ]; then
    [ -t 0 ] || die "no terminal to prompt on; use --bump LEVEL or --no-bump"
    echo "Current version: $current"
    read -r -p "Bump the version? [y/N] " answer
    case "$answer" in
        [yY]|[yY][eE][sS])
            read -r -p "Level (major, minor, patch) [patch]: " level
            level="${level:-patch}"
            check_level "$level"
            ;;
        ""|[nN]|[nN][oO])
            level=none
            ;;
        *)
            die "please answer y or n"
            ;;
    esac
fi

if [ "$level" = none ]; then
    version="$current"
else
    plan="$(bash "$SCRIPT_DIR/build_zip.sh" --bump "$level" --dry-run)"
    version="$(printf '%s\n' "$plan" | tr -d '\r' | sed -n 's/^Version to build: //p')"
fi

tag="v$version"
versioned_archive="blender_llm_addon-$version.zip"
if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
    die "tag $tag already exists; bump the version"
fi

backup=""
if [ -e "$versioned_archive" ]; then
    backup="$(mktemp)"
    cp -- "$versioned_archive" "$backup"
fi

start_commit="$(git rev-parse HEAD)"
released=false
restore_on_failure() {
    status=$?
    if [ "$status" -ne 0 ] && [ "$released" = false ]; then
        if [ -n "$backup" ]; then
            cp -- "$backup" "$versioned_archive"
        else
            rm -f -- "$versioned_archive"
        fi
        git reset -q -- "$VERSION_FILE" "$INIT_FILE" "$ARCHIVE"
        git checkout -q -- "$VERSION_FILE" "$INIT_FILE" "$ARCHIVE"
        git reset -q --keep "$start_commit"
        echo "Release failed; changes were rolled back." >&2
    fi
    [ -z "$backup" ] || rm -f -- "$backup"
}
trap restore_on_failure EXIT

# Commit version metadata before building so BUILD_INFO names a clean commit.
if [ "$version" != "$current" ]; then
    printf '%s\n' "$version" > "$VERSION_FILE"
fi
bash "$SCRIPT_DIR/build_zip.sh" --sync-version
git add -- "$VERSION_FILE" "$INIT_FILE"
if ! git diff --cached --quiet; then
    git commit -q -m "Release $tag"
fi

bash "$SCRIPT_DIR/build_zip.sh"

git add -- "$ARCHIVE"
if ! git diff --cached --quiet; then
    git commit -q -m "Add $tag archive"
fi
released=true
git tag -a "$tag" -m "Release $tag"

echo "Released $tag (not pushed). To publish it:"
echo "  git push origin HEAD $tag"
