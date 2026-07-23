#!/usr/bin/env bash
# Write into a disposable copy of Camera Hub data — never touches the live library.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/.venv/bin/prompter"
[[ -x "$BIN" ]] || BIN="$(command -v prompter)"

SRC="${HOME}/Library/Application Support/Elgato/Camera Hub"
BASE="$(mktemp -d /tmp/prompter-smoke-XXXXXX)"
trap 'rm -rf "$BASE"' EXIT

mkdir -p "$BASE"
cp "$SRC/AppSettings.json" "$BASE/"
mkdir -p "$BASE/Texts"
# Minimal Texts copy not required for import (creates new GUID)

SCRIPT="$BASE/smoke.txt"
cat >"$SCRIPT" <<'EOF'
Smoke test for prompter CLI.

Line two.
EOF

"$BIN" doctor --base-dir "$BASE"
"$BIN" push "$SCRIPT" --name "prompter-smoke" --index 0 --base-dir "$BASE"
"$BIN" list --base-dir "$BASE"
"$BIN" pull --name "prompter-smoke" -o "$BASE/out.txt" --base-dir "$BASE"
grep -q "Smoke test" "$BASE/out.txt"
echo "smoke-safe OK ($BASE)"
