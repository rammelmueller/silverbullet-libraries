# SilverBullet Library Authoring Playbook

The meta-knowledge for creating, changing, testing and publishing
space-lua libraries in this repo — the mechanics, not any specific
library's content. Read before touching library code.

## What a library is here

- **One page per library** (`<Folder>/<Name>.md`): logic in `space-lua`
  block(s), styling in `space-style` block(s), rendered output through
  `widget.new{ html = … }`.
- **Frontmatter**: `name:` must match the page's installed path exactly
  (`Library/<user>/<Name>`); `files:` lists sibling pages shipped alongside
  (templates, assets) — they live at the same folder level in this repo.
- **Repo listing**: every library must appear in `REPO.md` as a data block
  with `uri` = full `https://github.com/owner/repo/blob/main/…` form (the
  `github:` short scheme drops path segments).
- Page templates inside a library: `tags: meta/template/page`,
  `suggestedName`, `command`, `key`, and a `frontmatter: |` block whose
  `${…}` interpolations (`${date.today()}`) resolve at page creation.
- Definition calls (`tag.define`, `config.set`) need a `-- boot: true`
  comment line in that `space-lua` block so they apply before indexing.

## The testing loop (testenv/)

```bash
testenv/testenv.sh start        # server on the configured port (per session)
testenv/testenv.sh sync [Lib]   # repo → space via `sb fs write`
testenv/testenv.sh verify [Lib] # smoke + widget evals + reboot log scan + screenshots
testenv/testenv.sh wipe         # system.wipeClient() — clears stale widget/style caches
testenv/testenv.sh reset        # rm + resync demo/fixture pages
```

- Loop: edit in repo → `sync` → `verify` → **view the PNGs**
  (`.testspace/shots/`) → repeat.
- `sync` writes pages through SilverBullet itself, so the space reloads
  scripts instantly. **2.12.1 has no lint-on-write and Lua parse errors are
  silent** — a broken block loads nothing and nothing tells you; the only
  signals are `sync`+`verify` (reboot error scan) and `sb logs`.
- `wipe` matters: older renders of a library keep living in the client's
  widget/style caches. When CSS or behavior seems ignored, `wipe` first.
- The server starts with `SB_DISABLE_SERVICE_WORKER=1` — the browser's
  two-way sync would replay stale space state (resurrecting deleted files,
  flipping writes). Keep it.
- Never write debug files into `.testspace/data/space/` — any `.md` there is
  a live space page and its `space-style` blocks apply space-wide.

## Space Lua / SB 2.12.1 quirks

- `string.startsWith` / `endsWith` are **camelCase**.
- Page-object keys that collide with Lua keywords need bracket access:
  `p["repeat"]`.
- `index.tags()` (and friends) return query collections — iterate via
  `query[[from t = index.tags() …]]`, not `pairs`.
- Body `#hashtags` are indexed as hashtags but **do not appear in
  `page.tags`** — queries only see **frontmatter** tags. Diagnose with a
  query-only diagnostics page (see `Dev/KanbanDoctor` for the pattern).
- The `sb` CLI in this version: `eval`/`script` (no `lua`), no `--rendered`,
  no lint-on-write, `screenshot` has no `--page/--full-page` (navigate via
  `sb script 'editor.navigate("…")'` then `sb screenshot [--selector]`),
  `space add` is interactive-only (write the config JSON directly instead).
- Interactive syscalls (`editor.prompt`, `editor.confirm`) block headless
  tests — stub them: `pcall(function() editor.prompt = function() return "…" end end)`.
- Event construction for synthetic tests: `doc:createEvent("…")` +
  `initEvent(…, true, true)` + `dispatchEvent` (constructors like
  `Event.new` are not bridged). Dispatched events must bubble to reach
  document-level handlers.
- Dynamic JS property access from Lua works: `js.window["key_" .. k]`.
- Lua long strings `[[…]]` break on a stray `]]` in embedded JS; duplicate
  CLI/launch flags resolve last-wins (see `chromium-spawn`).

## Widget authoring conventions

- Render via `widget.new{ display = "block", html = … }`; styles ride in the
  library's `space-style` block and apply space-wide.
- One shared, DOM-delegated JS engine per interaction concern, installed
  once per session behind a flag; expose its install as a function any
  widget variant calls (a view that renders without the board must still
  bring the engine up).
- Lua event listeners stay **thin shims** that dispatch to global handler
  functions (`kanbanHandle…`-style) — handlers re-defined on every library
  evaluation, so updates reach live sessions without page reloads.
- Per-instance state: `js.window["<prefix><Prop>_<instanceKey>"]` where the
  instance key hashes the host page + serialized options. Never window-wide
  globals for per-widget state — that is a cross-widget leak.
- Every event-source button gets a class only its own handler matches —
  shared classes across widget variants double-fire handlers.
- Block-level children (title `<a>`) push inline siblings to a new line —
  wrap title + inline indicators in a flex row div.
- Guard optional APIs with `pcall` (template loading, version-specific
  syscalls): degrade to a fallback instead of killing the interaction.
- Frontmatter writes: quote YAML scalars when ambiguous; merge template
  frontmatter line-wise using `^key:` patterns.
- Configurable field keys via options (`{"SomeKey", "field"}`) instead of
  hardcoding frontmatter names — keeps libraries interoperable with spaces
  that use different conventions.
- If a template's `suggestedName` places new pages somewhere, queries must
  include that location — otherwise widget-added pages never appear.

## Adding a new library

1. Page under `<Folder>/<Name>.md` with matching frontmatter `name:`.
2. `files:` only for real siblings (templates/assets).
3. Register in `REPO.md`.
4. Demo page + fixture pages under `testenv/pages/` (one demo per library;
   fixtures drive the Expected section).
5. Register the library in `testenv/verify.py` TARGETS (smoke expression,
   widget evals, demo page, CSS selector for the element screenshot).
6. `sync` → `wipe` → `verify` → review PNGs.

## Troubleshooting quickies

- Empty render → check `sb logs -n 30` for Lua errors, then `sync`+`verify`
  (silent parse errors).
- Stale look → `wipe`.
- "Query finds nothing" → diagnostics page (index tag list, pages carrying
  the tag, recent pages as queries see them), then: frontmatter-vs-body
  tags, items-vs-pages, spelling, stale index (reboot).
- Port/bind denied → sandbox profile grants (listen ports, ephemeral range
  for Chrome CDP), not a library problem.

## Publishing

Push the repo, ensure `REPO.md` lists the library with the full blob URI,
then install/update from that URI in a space (`Library: Install`). `files:`
siblings ride along. Publishing from inside a space uses the `Share: Page`
GitHub flow.

## Known aging issues

- Fixture dates are seeded around 2026-11-22 — bump dates in
  `testenv/pages/` fixtures as days pass.
- Binaries are pinned 2.12.1; after an SB upgrade re-run `verify` — newer
  versions may regain lint-on-write/`--rendered` and shrink the quirks list.
