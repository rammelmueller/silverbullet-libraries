# SilverBullet Library Authoring Playbook

Everything a session needs to create, change, test and publish libraries in
this repo — plus the 2.12.1-specific quirks that cost us debugging time.
Read this before touching library code.

## What a library is here

- **One page per library** (`KanbanBoard/KanbanBoard.md`): logic via
  `space-lua` block(s), styling via `space-style` block(s), rendered widget
  HTML through `widget.new{ html = ... }`.
- **Frontmatter**: `name:` must match the page's installed path
  (`Library/rammelmueller/<Name>`); `files:` lists sibling pages shipped
  alongside (templates); repeated content lives in the page itself.
- **Repo listing**: every library must appear in `REPO.md` (data block with
  `uri` = full `https://github.com/owner/repo/blob/main/…` — the `github:`
  short scheme drops path segments).
- Page templates: `tags: meta/template/page` + `suggestedName`, `command`,
  `key`, `frontmatter: |` block with `${...}` interpolations
  (`${date.today()}` resolves at creation).

## The testing loop (testenv/)

```bash
testenv/testenv.sh start        # server on :3040 (lai per session)
testenv/testenv.sh sync [Lib]   # repo → space via `sb fs write`
testenv/testenv.sh verify [Lib] # smoke + widget evals + reboot log scan + screenshots
testenv/testenv.sh wipe         # system.wipeClient() — clears stale widget/CSS caches
testenv/testenv.sh reset        # rm + resync demo/fixture pages
```

- Loop: edit in repo → `sync` → `verify` → **view the PNGs**
  (`.testspace/shots/`) → repeat. All four libraries must stay PASS.
- `sync` writes pages through SilverBullet itself → the space reloads
  scripts instantly. **2.12.1 has no lint-on-write and parse errors are
  silent** — a broken `space-lua` block loads nothing and nothing tells you;
  `sync`+`verify` (or `sb logs`) is the only signal.
- `wipe` matters: older renders of the library keep living in the client's
  widget/style caches — when CSS seems ignored, `wipe` first.
- Headless checks run through the Runtime API (system Chromium found via
  `chromium-spawn`, which pins the CDP port — sandbox denies `bind(0)`).
- Server env in `testenv.sh start`: `SB_DISABLE_SERVICE_WORKER=1` — without it
  the browser's two-way sync replays stale space state (resurrecting deleted
  files, flipping writes). Never remove this in the test space.
- Never write files into `.testspace/data/space/` manually for debugging —
  any `.md` there becomes a live space page (style blocks inside it apply
  space-wide; we once chased a phantom border that way).

## Space Lua quirks (2.12.1)

- `string.startsWith` / `endsWith` are **camelCase**.
- Lua keywords (`repeat`) on page objects need bracket access: `p["repeat"]`.
- `index.tags()` returns a query collection — iterate via
  `query[[from t = index.tags() …]]`, not `pairs`.
- `editor.prompt`/`editor.confirm` are interactive: in headless tests stub
  them (`pcall(function() editor.prompt = function() return "…" end end)`).
- Body `#hashtags` are indexed as hashtags but **do not appear in
  `page.tags`** — board queries only match **frontmatter** tags
  (`Dev/KanbanDoctor` surfaces this).
- `template.fromPage` returns `(fn, table)` where `frontmatter` is the string
  block; wrap in `pcall` — a missing template page must degrade, not break
  the click.
- Frontmatter writes: quote YAML scalars when ambiguous (`updatePageFrontmatter`),
  and merge template frontmatter line-wise with `^key:` patterns.
- Page-object keys that are Lua keywords: `p["repeat"]`.
- Long JS strings: never emit `]]` inside `[[…]]` blocks; duplicate
  `--remote-debugging-port` flags: last wins (see chromium-spawn).
- Instantiating events for synthetic tests: `doc:createEvent("…")` +
  `initEvent(...,true,true)` → `dispatchEvent` (`Event.new` is not bridged).

## Widget-engine conventions (this repo)

- One shared, DOM-delegated engine (`kanbanInstallEngine`) plus view-specific
  engines; Lua listeners stay **thin shims** dispatching to global handlers
  (`kanbanHandleMove`, `kanbanHandleAdd`) so library updates reach live
  sessions.
- Per-instance state lives under `js.window["_kb<Prop>_<boardKey>"]`
  (boardKey = page + options hash). Never reintroduce window-wide globals —
  that was the chip-state leak bug.
- Give each event-source button a class only its own handler matches
  (`.kanban-add-card` vs `.kb-up-add-card`) or two listeners double-fire.
- Block-level elements (title `<a>`) wrap inline badges — wrap title +
  indicator in `.kanban-name-row` (flex) instead of relying on inline flow.

## Data model: task pages

- Page = task. Frontmatter: `status` (column), `snoozeDate` (the **day
  field** everywhere — upcoming lanes, roll, reschedule; the status board
  hides future-snoozed pages), `urgency` (sort), `repeat` (Todoist-style:
  `daily|Nd|Nw|weekly|monthly|mo,we,fr`, next occurrence strictly after
  today, month-end clamp), `due` = plain display field, `tags` frontmatter
  (NOT body hashtags) for filtering, `creationDate` for sort tie-break.
- Shipped template writes `snoozeDate: ${date.today()}` → tasks enter the
  Today lane; queries scoped to a folder must include the template's
  `suggestedName` (`tasks/`) or ghost-added tasks stay invisible
  (documented in Known Limitations + `{"Tags", …}` doubles as required
  filter on both widgets).
- Per-view state (chips etc.) is keyed under `data-board-key` on the root;
  `Done` option marks completion columns; drop into Done rolls recurring.

## Publishing

Push to `rammelmueller/silverbullet-libraries`, ensure `REPO.md` lists the
library with the full blob URI, then in a space run `Library: Install` /
update from that URI. `files:` siblings ride along; share via the
`Share: Page` GitHub flow when publishing from inside a space.

## Known aging issues

- Fixture dates are seeded around 2026-11-22 — bump `snoozeDate`/`due` in
  `testenv/pages/Dev-Fixtures-*` as days pass.
- Binaries are 2.12.1; after upgrading SB (edge or later releases), re-run
  `verify` — the CLI may regain `lua`/`--rendered`/lint-on-write and the
  quirks table should shrink.
