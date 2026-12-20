---
name: cov
description: Show test coverage gaps compactly.
disable-model-invocation: true
---

Run `unset VIRTUAL_ENV; uv run pytest --cov -q -p no:cacheprovider 2>&1 | tail -25` and summarise which files/lines lack coverage
and which untested behaviour matters most. Do not paste the whole table.
