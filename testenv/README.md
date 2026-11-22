# testenv — local SilverBullet library test environment

Fast edit → feedback loop for the libraries in this repo, without touching any
real space. A private SilverBullet server (v2.12.1 binaries in
`.testspace/bin/`) serves the gitignored `.testspace/` space on
`http://localhost:${SB_PORT:-3040}`; you can open it in a browser any time
(login `admin` / `testpw`, or continue as visitor — both have write access).

## Loop

```bash
testenv/testenv.sh start          # boot test server for this session
testenv/testenv.sh sync           # write library pages + demo pages via `sb fs write`
                                  # → immediate load-error / lint report per page
# ... edit library files in the repo ...
testenv/testenv.sh sync           # re-write changed ones (or: sync Reminder)
testenv/testenv.sh verify         # smoke + space.lint + rendered text + client
                                  #   logs + full-page screenshots (→ .testspace/shots/)
testenv/testenv.sh verify Reminder   # single library
```

Every `sync` writes pages through SilverBullet itself, so it reloads Space
Lua/Style instantly and reports script problems (exit code 9). `verify` then
checks the library the way a user experiences it: lint (directive/widget
render failures), rendered page text, headless-client console errors, and an
actual screenshot I (the agent) can view.

## Layout

The full library-authoring playbook — Space Lua quirks, the task data model,
engine conventions, publishing and troubleshooting — lives in
**`testenv/PLAYBOOK.md`**. Read it before library work.

- `testenv.sh` — orchestration (start/stop/status/sync/verify/reset/shot/lua/query)
- `sync.py` — parses each library's frontmatter (`name:`, `files:`) and maps
  repo files to their installed locations (`Library/rammelmueller/…`), writing
  via `sb fs write --overwrite`; also syncs `REPO.md` → `Library/Repository/rammelmueller`
- `verify.py` — per-library checks + screenshots (PNG into `.testspace/shots/`)
- `pages/` — demo + fixture pages synced to `Dev/…` in the test space
  (`Dev/Index`, `Dev/{Library}Demo`, fixtures under `Dev/Fixtures/`)
- `.testspace/` — gitignored: `bin/`, `data/` (server data incl. space),
  `sb-config/` (CLI config), `log/`, `shots/`

## One-time setup

Binaries are committed to disk already; if `.testspace/bin` is missing, fetch
`silverbullet-server-linux-x86_64.zip` + `sb-linux-x86_64.zip` from the
SilverBullet 2.12.1 GitHub release and unzip into `.testspace/bin/`, then:

```bash
testenv/testenv.sh setup    # provisions .testspace/data via `silverbullet setup`
testenv/testenv.sh start    # then per session: start
```

## Notes

- Reset mutated demo state with `testenv/testenv.sh reset`.
- Libraries appear under `Library/rammelmueller/<Name>` exactly as a user
  installation would; demo pages live under `Dev/…` so library behavior is
  exercised cross-page, like real usage.
- The server is localhost-only and freshly provisionable — nothing here is
  precious; `.testspace/` can be deleted and rebuilt any time.
