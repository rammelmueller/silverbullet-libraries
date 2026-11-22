This is a repo containing libraries for Silverbullet (an extensible note taking app) written in space-lua.
- All libraries are single-file by default: logic, style and whatever else is needed lives in one library page.
- Additional pages or files (e.g. page templates) may only be shipped alongside a library via the official `files:` frontmatter mechanism; they must live in this repo at the same folder level as the library page.
- All libraries must be in the list in `REPO.md`
- Library URIs pointing at nested repo paths must use the full `https://github.com/owner/repo/blob/main/path` form; the `github:` short scheme only supports top-level files (its handler drops path segments)

## Library testing environment

Local SilverBullet test space for rapid library iteration lives in `testenv/` (harness) + `.testspace/` (gitignored runtime state), server at http://localhost:3040 (login admin/testpw, visitor write).

**Read `testenv/PLAYBOOK.md` before any library work** — it is the canonical playbook: the testing loop, Space Lua 2.12.1 quirks, the task data model (day field = snoozeDate), widget-engine conventions, publishing and troubleshooting.

- Binaries (v2.12.1 linux-x86_64): `.testspace/bin/{silverbullet,sb}` + `chromium-spawn` wrapper that pins Chrome's CDP port to a sandbox-granted port (bind(0) is mediated-denied).
- Loop: `testenv/testenv.sh start` → `sync` (writes pages via `sb fs write`, instant server reload) → `verify [Lib]` (smoke eval, widget HTML evals, reboot + client-error log scan, screenshots into `.testspace/shots/` — view the PNGs) → `wipe` when stale widget/style caches make changes look ignored.
- 2.12.1 quirks (full list in the playbook): CLI uses `eval`/`script` (no `lua`), no `--rendered`, no `space.lint`/lint-on-write (parse errors are silent — always `sync`+`verify`), `screenshot` has no `--page/--full-page` (navigate via `sb script`, then `sb screenshot [--selector]`), `space add` is interactive-only.
- Server env: `SB_DISABLE_SERVICE_WORKER=1` (set by `testenv.sh start`) — the browser's two-way sync must never touch the test space; it replays stale state.
- Status: the loop is fully validated — all 3 libraries + `KanbanUpcoming` sync clean and verify PASS; screenshots visually confirmed. Space Lua has `string.startsWith` (camelCase), not `startswith`.
- Kop environment note: opencode must run with profile `opencode-private-project` (grants: listen ports 3005-3070, ephemeral open range for Chrome CDP, unix sockets under `$HOME/.cache/nono/base/tmp`, release-assets domain). Server lifecycle is per-session: `testenv.sh start` on first use each session.