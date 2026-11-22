This is a repo containing libraries for Silverbullet (an extensible note taking app) written in space-lua.
- All libraries are single-file by default: logic, style and whatever else is needed lives in one library page.
- Additional pages or files (e.g. page templates) may only be shipped alongside a library via the official `files:` frontmatter mechanism; they must live in this repo at the same folder level as the library page.
- All libraries must be in the list in `REPO.md`
- Library URIs pointing at nested repo paths must use the full `https://github.com/owner/repo/blob/main/path` form; the `github:` short scheme only supports top-level files (its handler drops path segments)

## Library testing environment

Local SilverBullet test space for rapid library iteration lives in `testenv/` (harness) + `.testspace/` (gitignored runtime state), server at http://localhost:3040 (login admin/testpw, visitor write).

- Binaries (v2.12.1 linux-x86_64): `.testspace/bin/{silverbullet,sb}` + `chromium-spawn` wrapper that pins Chrome's CDP port to a sandbox-granted port (bind(0) is mediated-denied).
- Loop: `testenv/testenv.sh start` → `sync` (writes pages via `sb fs write`, instant server reload) → `verify [Lib]` (smoke eval, widget HTML evals, reboot + client-error log scan, screenshots into `.testspace/shots/` — view the PNGs).
- 2.12.1 quirks: CLI uses `eval`/`script` (no `lua`), no `--rendered`, no `space.lint`/lint-on-write, `screenshot` has no `--page/--full-page` (navigate via `sb script`, then `sb screenshot [--selector]`), `space add` is interactive-only (config is `.testspace/sb-config/silverbullet/config.json`, already correct → point it at 3040).
- Status: the loop is fully validated — all 3 libraries sync clean, verify PASS (smoke evals, widget HTML evals, zero client errors after reboot), and screenshots are visually confirmed (Kanban columns/fields/snooze buttons, Reminder sticky wall, Dashboard masonry tiles). Watch out: Space Lua has `string.startsWith` (camelCase), not `startswith`.
- Environment note: opencode must run with profile `opencode-private-project` (grants: listen ports 3005-3070, ephemeral open range for Chrome CDP, unix sockets under `$HOME/.cache/nono/base/tmp`, release-assets domain). Server lifecycle is per-session: `testenv.sh start` on first use each session.