#!/usr/bin/env bash
# Stop-Hook: Ruff + pytest erzwingen. Schweigt bei Erfolg; bei Fehlern Exit 2 mit gekürzter Ausgabe.
cd "$CLAUDE_PROJECT_DIR" || exit 0
unset VIRTUAL_ENV
STAMP=.claude/.last_ok
# Endlosschleife vermeiden: beim zweiten Stop-Versuch durchlassen
grep -q '"stop_hook_active": *true' && exit 0
# Nichts geändert seit dem letzten grünen Lauf -> überspringen
if [ -f "$STAMP" ] && [ -z "$(find src tests design pyproject.toml \( -name '*.py' -o -name 'tiles.md' -o -name pyproject.toml \) -newer "$STAMP" -print -quit)" ]; then
  exit 0
fi
out=$({ uv run ruff format -q . && uv run ruff check -q . \
  && uv run pytest -q -x --tb=short --no-header -p no:cacheprovider; } 2>&1) \
  || { echo "$out" | tail -n 40 >&2; exit 2; }
touch "$STAMP"
