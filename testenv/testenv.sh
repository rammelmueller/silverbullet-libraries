#!/usr/bin/env bash
# testenv.sh — local SilverBullet test space for developing repo libraries.
#
#   ./testenv.sh setup             provision space + register CLI (binaries preinstalled)
#   ./testenv.sh start             start the test server (port ${SB_PORT:-3040})
#   ./testenv.sh stop | restart | status
#   ./testenv.sh sync [Lib ...]    write repo libraries + demo pages via `sb fs write`
#                                  (reports load errors & lint per file; nonzero on failure)
#   ./testenv.sh verify [Lib ...]  smoke + lint + render + client logs + screenshots
#   ./testenv.sh reset             re-seed demo pages (rm + sync all)
#   ./testenv.sh shot <page> [args...]   manual sb screenshot helper
#   ./testenv.sh lua <code> | query <q> | client-logs | server-log
#
# The server binds localhost only; space auth is admin/testpw + visitor write.

set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$ROOT/.testspace"
BIN="$T/bin"
PORT="${SB_PORT:-3040}"
URL="http://localhost:$PORT"
export SB_CHROME_PATH="$BIN/chromium-spawn"
export SB_CHROME_DATA_DIR="$HOME/.cache/nono/base/tmp/sb-chrome-data"
# 2.12.1 CLI resolves its config under $XDG_CONFIG_HOME/silverbullet (no SB_CONFIG_DIR yet)
export XDG_CONFIG_HOME="$T/sb-config"
export SB_TESTDIR="$T"
SERVER="$BIN/silverbullet"
SB="$BIN/sb"
LOG="$T/log/server.log"
ADMIN_USER="admin"
ADMIN_PW="testpw"

die() { echo "testenv: $*" >&2; exit 1; }

running_pid() { pgrep -f "silverbullet -p $PORT $T/data$" 2>/dev/null | head -1; }

cmd_setup() {
  if [ ! -x "$SERVER" ] || [ ! -x "$SB" ]; then die "binaries missing in $BIN — fetch
    silverbullet-server-linux-x86_64.zip and sb-linux-x86_64.zip from
    https://github.com/silverbulletmd/silverbullet/releases (2.12.1) and unzip into $BIN"; fi
  if [ ! -f "$T/data/spaces.json" ]; then
    "$SERVER" setup --admin "$ADMIN_USER:$ADMIN_PW" --space libdev --space-folder space "$T/data"
  fi
  python3 - "$T/data/spaces.json" <<'EOF'
import json, sys
p = sys.argv[1]
cfg = json.load(open(p))
changed = False
for v in cfg.values():
    if v.get("access") != "write":
        v["access"] = "write"; changed = True
json.dump(cfg, open(p, "w"))
print("space access: write" if changed else "space access already write")
EOF
  # upsert the CLI space connection directly in its config file
  # (2.12.1 `sb space add` is interactive-only; config layout is plain JSON)
  python3 - "$T" "$URL" <<'EOF'
import json, pathlib, sys, uuid
t, url = sys.argv[1], sys.argv[2]
cfg_dir = pathlib.Path(t) / "sb-config" / "silverbullet"
cfg_dir.mkdir(parents=True, exist_ok=True)
cfg_path = cfg_dir / "config.json"
cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {"spaces": []}
spaces = [s for s in cfg.get("spaces", []) if s.get("name") != "dev"]
spaces.append({"id": str(uuid.uuid4()), "name": "dev", "url": url, "auth": {"method": "none"}})
cfg["spaces"] = spaces
cfg_path.write_text(json.dumps(cfg))
print(f"sb space 'dev' -> {url}")
EOF
  echo "setup done — next: ./testenv.sh start && ./testenv.sh sync"
}

cmd_start() {
  if running_pid >/dev/null; then echo "already running (pid $(running_pid))"; return 0; fi
  if [ ! -x "$SERVER" ]; then die "server binary missing ($SERVER) — run setup"; fi
  mkdir -p "$T/log" "$T/shots"
  setsid nohup env SB_DISABLE_SERVICE_WORKER=1 "$SERVER" -p "$PORT" "$T/data" > "$LOG" 2>&1 &
  for _ in $(seq 1 40); do
    curl -s -o /dev/null "$URL/" && echo "server ready (pid $(running_pid)) at $URL" && return 0
    sleep 0.5
  done
  echo "server did not become ready; log tail:"
  tail -20 "$LOG"; return 1
}

cmd_stop() {
  local pid; pid=$(running_pid)
  [ -z "$pid" ] && { echo "not running"; return 0; }
  kill "$pid" 2>/dev/null
  for _ in $(seq 1 20); do running_pid >/dev/null || break; sleep 0.5; done
  running_pid >/dev/null && { kill -9 "$pid" 2>/dev/null; sleep 1; }
  echo "stopped"
}

cmd_wipe() {
  "$SB" --url="$URL" script --file /dev/stdin <<'WIPEEOF'
system.wipeClient()
return true
WIPEEOF
  echo "client caches wiped"
}

cmd_status() {
  local pid; pid=$(running_pid)
  echo "server: $([ -n "$pid" ] && echo "running (pid $pid)" || echo "not running")"
  curl -s -o /dev/null -w "http:   %{http_code}\n" "$URL/"
}

cmd_reset() {
  python3 - "$URL" <<'EOF'
import os, subprocess, sys
T = os.environ["SB_TESTDIR"]
ev = {**os.environ, "XDG_CONFIG_HOME": f"{T}/sb-config"}
for page in ("Dev/ReminderDemo", "Dev/KanbanDemo", "Dev/DashboardDemo", "Dev/UpcomingDemo", "Dev/Index",
             "Dev/Fixtures/RemDue", "Dev/Fixtures/RemFuture",
             "Dev/Fixtures/TaskOpen", "Dev/Fixtures/TaskWaiting", "Dev/Fixtures/TaskColdOpen",
             "Dev/Fixtures/TaskToday", "Dev/Fixtures/TaskOverdue", "Dev/Fixtures/TaskRepeat"):
    subprocess.run([f"{T}/bin/sb", "--url", sys.argv[1], "fs", "rm", f"{page}.md"],
                   env=ev, capture_output=True)
print("demo pages removed")
EOF
  python3 "$ROOT/testenv/sync.py" all
}

case "${1:-help}" in
  setup) cmd_setup ;;
  start) cmd_start ;;
  stop) cmd_stop ;;
  restart) cmd_stop; cmd_start ;;
  wipe) cmd_wipe ;;
  status) cmd_status ;;
  sync) exec python3 "$ROOT/testenv/sync.py" "${@:2}" ;;
  verify) exec python3 "$ROOT/testenv/verify.py" "${@:2}" ;;
  reset) cmd_reset ;;
  shot) mkdir -p "$T/shots"; "$SB" screenshot "$T/shots/manual.png" --page "${2:?page needed}" "${@:3}" ;;
  lua|eval) "$SB" eval "${2:?code needed}";;
  query) "$SB" query "${2:?query needed}";;
  client-logs) "$SB" logs -n 40 ;;
  server-log) tail -n "${2:-40}" "$LOG" ;;
  help|*) echo "usage: testenv.sh {setup|start|stop|restart|status|wipe|sync [Lib...]|verify [Lib...]|reset|shot <page>|lua <code>|query <q>|client-logs|server-log}";;
esac
