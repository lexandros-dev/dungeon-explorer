#!/usr/bin/env bash
# SessionStart-Hook: prüft, ob design/tiles.md zum Code passt. Schweigt bei Erfolg;
# bei Abweichung landet die Meldung (stdout) im Kontext der neuen Sitzung.
cd "$CLAUDE_PROJECT_DIR" || exit 0
unset VIRTUAL_ENV
out=$(uv run pytest -q --tb=line --no-header -p no:cacheprovider tests/test_tiles_doc.py 2>&1) && exit 0
echo "ACHTUNG: design/tiles.md (Tile-Katalog) ist nicht mehr aktuell. Teile das dem Nutzer mit und aktualisiere den Katalog, bevor du Tiles änderst."
echo "$out" | grep -E "^(FAILED|E |/|.*Fehlende)" | head -n 10
exit 0
