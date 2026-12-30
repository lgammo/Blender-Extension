#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ -n "${PYTHON:-}" ]; then
    python_command="$PYTHON"
elif python3 -c '' >/dev/null 2>&1; then
    python_command=python3
else
    python_command=python
fi

exec "$python_command" "$SCRIPT_DIR/build_zip.py" "$@"
