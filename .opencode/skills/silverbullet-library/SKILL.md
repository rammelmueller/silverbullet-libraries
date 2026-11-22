---
name: silverbullet-library
description: "Use when working in the silverbullet-libraries repo, or on any SilverBullet space-lua library: creating or editing libraries, running the testenv loop (sync/verify/wipe), verifying widgets, troubleshooting queries or rendering, and publishing a library."
---

# SilverBullet library development (meta)

The mechanics for working on space-lua libraries in this repo — what a
library is, how to test and verify it, how to author widgets reliably, and
how to troubleshoot. The canonical playbook lives in this repo — read it
first:

    testenv/PLAYBOOK.md

`AGENTS.md` in the repo root adds environment-specific notes (binaries,
port grants, profile, per-session server lifecycle). Highlights:

- **Loop**: `testenv/testenv.sh start → sync [Lib] → verify [Lib] → view
  screenshots in .testspace/shots/`, plus `wipe` for stale widget/style
  caches (old renders persist client-side) and `reset` for fixture pages.
  Server starts with `SB_DISABLE_SERVICE_WORKER=1` — browser two-way sync
  would replay stale space state.
- **Space Lua 2.12.1 quirks**: `string.startsWith` camelCase, lua-keyword
  page keys via `p["repeat"]`-style bracket access, `index.tags()` as a
  query collection, no lint-on-write (silent parse errors — always
  `sync`+`verify` and check `sb logs`), `sb` uses `eval`/`script` with
  navigation-based screenshots, `space add` is interactive-only.
- **Widget authoring**: DOM-delegated engines installed once behind a flag
  and callable by every widget variant; thin Lua shims dispatching to
  global handlers; per-instance state hashed from page + options under
  `js.window[…]; unique event-source class names (double-fire otherwise);
  flex rows for inline indicators next to block-level titles; pcall guards
  around optional APIs; YAML-safe frontmatter writes; configurable field
  keys via options rather than hardcoded frontmatter names.
- **Model gotchas that bite every library**: body `#hashtags` never match
  page-tag queries (frontmatter only); a template's `suggestedName`
  location must be included in widget queries or created pages stay
  invisible; interactive syscalls need stubs in headless tests.
- **Troubleshooting**: query-only diagnostics pages (tag list, pages
  carrying a tag, recent pages as the query engine sees them) can be
  dropped into any space; `sb logs` and reboot-scans for silent errors.

Creating a NEW library: follow the playbook's checklist (single page with
matching `name:`, `files:` for real siblings, `REPO.md` listing with the
full blob URI) and add demo + fixture pages under `testenv/pages/` plus an
entry in `testenv/verify.py`'s TARGETS.
