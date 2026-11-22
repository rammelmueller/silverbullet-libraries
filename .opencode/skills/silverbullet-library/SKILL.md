---
name: silverbullet-library
description: "Use when working in the silverbullet-libraries repo, or on any SilverBullet space-lua library: creating or editing libraries, the testenv loop (sync/verify/wipe), troubleshooting boards or the KanbanUpcoming swimlane view, task data model questions (snoozeDate/repeat/tags), or publishing a library."
---

# SilverBullet library development

The canonical playbook lives in this repo — read it first:

    testenv/PLAYBOOK.md

`AGENTS.md` in the repo root adds environment-specific notes (port grants,
profile, binaries). The playbook covers:

- **The testing loop**: `testenv/testenv.sh start → sync [Lib] → verify [Lib] →
  view screenshots in .testspace/shots/`, plus `wipe` for stale widget/style
  caches and `reset` for fixture pages. The server starts with
  `SB_DISABLE_SERVICE_WORKER=1` — keep it that way (browser two-way sync
  replays stale space state otherwise).
- **Space Lua 2.12.1 quirks**: `string.startsWith` camelCase, lua-keyword page
  keys via `p["repeat"]`, `index.tags()` as a query collection, no lint-on-write
  (silent parse errors — always `sync`+`verify`), `sb` uses `eval`/`script`
  (no `lua`, no `--rendered`), screenshots via `sb script` navigation +
  `sb screenshot [--selector]`, `space add` is interactive-only.
- **Task data model**: page = task; `snoozeDate` is the day field everywhere
  (upcoming lanes, recurring roll, reschedule; `{"DayKey", …}` option to
  override); `repeat` grammar is Todoist-style with next-occurrence-after-today
  and month-end clamp; frontmatter tags only (body `#hashtags` never match
  page queries); `Done` option gates completion columns; board queries must
  include the template's `tasks/` prefix for ghost-added tasks.
- **Widget engine conventions**: one DOM-delegated shared engine plus
  view-specific engines; Lua listeners are thin shims dispatching to global
  handlers; per-instance state under `js.window["_kb<Prop>_<boardKey>]`;
  unique event-source class names per widget (double-fire otherwise);
  `kanban-name-row` flex wrapper when block-level titles need inline badges.
- **Troubleshooting**: `Dev/KanbanDoctor` page (query-only, works in any
  space — body hashtags vs frontmatter, index visibility), `sb lua` checks,
  client log scans, and the session-proven failure catalog (sync `.md.md`
  double suffix, ghost double-fire, stale space-style cache duplicates).

When creating a NEW library: follow the playbook's "What a library is here"
checklist (single page, matching `name:` frontmatter, `files:` for templates,
`REPO.md` listing with the full blob URI) and add demo + fixture pages to
`testenv/pages/` plus the new entry to `testenv/verify.py`'s TARGETS.
