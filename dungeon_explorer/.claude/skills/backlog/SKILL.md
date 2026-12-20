---
name: backlog
description: Implement one backlog item (DE-xx) of the roadmap, tests first, then update the docs.
disable-model-invocation: true
argument-hint: DE-xx
---

Implement backlog item $ARGUMENTS.

1. Read only its row: `grep "$ARGUMENTS " design/roadmap.md`. Read the milestone context only if needed.
2. Read the relevant section of `design/dungeon_explorer_uml.md` and, if tiles are involved, `design/tiles.md`.
   Check `README.md` ("Goal", "World") that the item fits the game idea; if the row is ambiguous, ask.
3. Present a short plan (files, new/changed classes, tests) and wait for approval unless it is trivial.
4. Write the tests first (`tests/test_<feature>.py`, use `layout(...)`, `make_game`, `press`, seeded rng), then implement.
   Keep `Game.handle_key` deterministic.
5. Update: status in `design/roadmap.md`, "Features" in `README.md`, `design/tiles.md` (tiles), UML (architecture).
6. Do not run ruff/pytest manually; the Stop hook does it. Before finishing, always run the `design-reviewer` agent
   on the diff and fix every real finding (or state briefly why a finding is not applied). Report its result in one or two lines.
7. Do not commit unless asked. Proposed message: `$ARGUMENTS short description`.
