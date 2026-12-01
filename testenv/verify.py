#!/usr/bin/env python3
"""Autonomous verification of synced libraries in the local test space.

Adapted to the SilverBullet 2.12.1 CLI surface (eval/script, no space.lint,
no lint-on-write, manual navigation for screenshots).

Per library (targets = repo dir names):
  1. smoke: the widget symbols must exist
  2. widget function evals — the HTML they render (Lua errors surface here)
  3. space reboot + headless-client log scan since the boot marker
     (script load errors / widget render failures appear as [Error] lines)
  4. navigate to the demo page and screenshot it (widget element or viewport)

Usage: verify.py [LibName ...]
"""
import json
import os
import pathlib
import datetime
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / ".testspace"
SB = str(T / "bin" / "sb")
PORT = os.environ.get("SB_PORT", "3040")
URL = f"http://localhost:{PORT}"
SHOTS = T / "shots"

TARGETS = {
    "KanbanBoard": {
        "demo": "Dev/KanbanDemo",
        "smoke": "type(KanbanBoard)",
        "evals": [
            "KanbanBoard(query[[from index.tag 'page' limit 1]],"
            "{ {'Column','status'}, {'Columns', {{'open','To Do','purple'}}} })",
            "KanbanBoard(query[[from index.tag 'page' limit 1]],"
            "{ {'Column','status'}, {'Columns', {{'open','To Do','purple'}}},"
            " {'Done', {'done'}} })"
        ],
        "selector": ".kanban-board",
    },
    "Reminder": {
        "demo": "Dev/ReminderDemo",
        "smoke": "type(get_active_reminders)",
        "evals": ["get_active_reminders()", "ReminderWall(nil, {{'MaxPerLine', 3}})"],
        "selector": ".rem-wall",
    },
    "DashboardElements": {
        "demo": "Dev/DashboardDemo",
        "smoke": "type(Dashboard)",
        "evals": ["Dashboard{{'Columns', 3}, {'Tiles', 'dashboard-demo'}}"],
        "selector": ".dash-board",
    },
    "KanbanUpcoming": {
        "demo": "Dev/UpcomingDemo",
        "smoke": "type(KanbanUpcoming)",
        "evals": [
            "KanbanUpcoming(query[[from item = index.tag 'page' where "
            "table.includes(item.tags, 'task') and string.startsWith(item.ref, "
            "'Dev/Fixtures/')]], {{'Days', 9}, {'Done', {'done'}}})"
        ],
        "selector": ".kb-upcoming",
    },
}


def sb_env():
    env = dict(os.environ)
    env["XDG_CONFIG_HOME"] = str(T / "sb-config")
    return env


def sb(*args, timeout=120, text_stdin=None):
    return subprocess.run([SB, f"--url={URL}", *args], capture_output=True,
                          text=True, env=sb_env(), timeout=timeout,
                          input=text_stdin if text_stdin is not None else None)


def lib_page(lib):
    lib_md = ROOT / lib / f"{lib}.md"
    name = None
    if lib_md.is_file():
        try:
            head = lib_md.read_text()
        except OSError:
            head = ""
        m = re.search(r"^name:\s*(.+)$", head.split("\n---")[0], re.M) \
            if head.startswith("---") else None
        if m:
            name = m.group(1).strip().strip('"')
    return name or f"Library/rammelmueller/{lib}"


def iso_to_ts(iso):
    try:
        return datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").timestamp()
    except ValueError:
        return None


def logs_errors(since_ts=None):
    r = sb("logs", "-n", "300", timeout=90)
    if r.returncode != 0:
        return [], f"logs unreadable: {(r.stderr or '').strip()[:200]}"
    errs = []
    for line in (r.stdout or "").splitlines():
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2}T\d{2}:\d{2}:\d{2}Z) \[(\w+)\] (.*)$", line)
        if not m:
            continue
        ts = iso_to_ts(m.group(2))
        level = m.group(4).lower()
        body = m.group(5)
        if level == "error":
            if since_ts is None or (ts is not None and ts >= since_ts - 1):
                if "favicon" not in body.lower():
                    errs.append(body[:400])
    return errs, None


def run(lib, shared_reboot_ts=None):
    cfg = TARGETS[lib]
    demo = cfg["demo"]
    issues, notes = [], []

    # 1. smoke
    r = sb("eval", cfg["smoke"])
    if r.returncode != 0:
        issues.append(f"smoke {lib}: {(r.stderr or r.stdout).strip()[:300]}")
    else:
        got = (r.stdout or "").strip().strip('"')
        if got not in ("function", "table"):
            issues.append(f"smoke {lib}: expected function/table, got {got}")
        else:
            notes.append(f"smoke {lib}: {got}")

    # 2. widget function evals
    for expr in cfg["evals"]:
        r = sb("eval", expr, timeout=180)
        out = (r.stdout or "").strip()
        if r.returncode != 0:
            issues.append(f"eval `{expr[:60]}`: {(r.stderr or '').strip()[:300]}")
        else:
            notes.append(f"eval `{expr[:60]}` -> {len(out)} chars")

    # 3. errors since the shared reboot (script load + widget render failures)
    if shared_reboot_ts is not None:
        errs, err = logs_errors(shared_reboot_ts)
        if err:
            issues.append(err)
        else:
            notes.append(f"client error lines since reboot: {len(errs)}")
            for e in errs[:6]:
                issues.append(f"client: {e}")

    # 4. navigate + screenshot
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = SHOTS / f"{lib}-demo.png"
    proc = sb("script", text_stdin=(f'editor.navigate("{demo}")\nreturn true\n'))
    if proc.returncode != 0:
        issues.append(f"navigate {demo}: {(proc.stderr or proc.stdout).strip()[:300]}")
        shot = None
    else:
        # widget rendering is async: retry the element screenshot before falling
        # back to the whole viewport (a miss can also mean a Lua error box)
        ok = False
        for attempt in range(6):
            time.sleep(1.5)
            proc2 = subprocess.run([SB, f"--url={URL}", "screenshot", str(shot),
                                    "--selector", cfg["selector"]],
                                   capture_output=True, text=True, env=sb_env(), timeout=240)
            if proc2.returncode == 0:
                ok = True
                notes.append(f"screenshot `{cfg['selector']}` -> {shot.name}")
                break
        if not ok:
            proc3 = subprocess.run([SB, f"--url={URL}", "screenshot", str(shot)],
                                   capture_output=True, text=True, env=sb_env(), timeout=240)
            if proc3.returncode != 0:
                issues.append(f"screenshot {demo}: {(proc2.stderr or proc3.stderr or '').strip()[:300]}")
                shot = None
            else:
                issues.append(f"selector `{cfg['selector']}` never appeared (viewport fallback used, {shot.name}); "
                              "check for a Lua error box on the page")
    

    return issues, notes, shot


def reboot_and_get_ts():
    r = sb("script", text_stdin='system.reboot("verify")\nreturn true\n', timeout=180)
    if r.returncode != 0:
        return None, f"reboot failed: {(r.stderr or r.stdout).strip()[:300]}"
    time.sleep(2.5)
    r2 = sb("logs", "-n", "5", timeout=60)
    marker = None
    for line in reversed((r2.stdout or "").splitlines()):
        if "Booting" in line or "Loading" in line or "scripts loaded" in line.lower() \
                or "Boot]" in line or "Queueing" in line:
            m = re.match(r"^(\S+-\S+-\S+T\S+:\S+:\S+Z) \[", line)
            if m:
                marker = iso_to_ts(m.group(1))
                break
    return (marker or datetime.datetime.now(datetime.UTC).timestamp() - 60), None


def main():
    targets = [a for a in sys.argv[1:] if a in TARGETS] or list(TARGETS)
    reboot_ts, err = reboot_and_get_ts()
    if err:
        print(f"  ⚠ {err} — boot-error scan degraded")
    failed = False
    for lib in targets:
        print(f"\n=== {lib} ===")
        issues, notes, shot = run(lib, shared_reboot_ts=reboot_ts)
        for n in notes:
            print(f"  · {n}")
        for i in issues:
            failed = True
            print(f"  ✗ {i}")
        if shot:
            print(f"  → screenshot: {shot}")
        print("  PASS" if not issues else "  FAIL")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
