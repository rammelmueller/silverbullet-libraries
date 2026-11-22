#!/usr/bin/env python3
"""Sync repo library pages and testenv demo pages into the local SilverBullet
test space via `sb fs write --overwrite`.

Every write reloads the space's scripts and reports load errors / lint
problems (sb exit code 9 = written but with problems). This sync surfaces
those immediately as a per-file report, so iteration feedback is instant.
"""
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / ".testspace"
SB = str(T / "bin" / "sb")
PORT = os.environ.get("SB_PORT", "3040")
URL = f"http://localhost:{PORT}"
REPO_TARGET = "Library/Repository/rammelmueller.md"
PAGES_DIR = ROOT / "testenv" / "pages"


def sb_env():
    env = dict(os.environ)
    env["XDG_CONFIG_HOME"] = str(T / "sb-config")
    return env


def sb(*args, **kw):
    return subprocess.run([SB, f"--url={URL}", *args], capture_output=True,
                          text=True, env=sb_env(), timeout=120, **kw)


def frontmatter(text):
    """Return (name, files) from a markdown page's frontmatter."""
    fm = ""
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if m:
        fm = m.group(1)
    name_m = re.search(r"^name:\s*(.+)$", fm, re.M)
    name = name_m.group(1).strip().strip('"') if name_m else None
    files = []
    files_m = re.search(r"^files:\n((?:\s*-\s+\S+\n?)+)", fm, re.M)
    if files_m:
        for line in files_m.group(1).splitlines():
            entry = line.split("-", 1)[1].strip().strip('"')
            if entry:
                files.append(entry)
    return name, files


def write_page(page, source, results):
    data = source.read_text()
    base = page.rsplit('/', 1)[-1]
    target = page + '.md' if '.' not in base else page
    r = sb("fs", "write", target, "--overwrite", "--file", str(source))
    status = "ok"
    detail = ""
    if r.returncode == 0:
        status = "ok"
    elif r.returncode == 9:
        status = "PROBLEMS"
        detail = (r.stderr or "").strip()
    else:
        status = "FAILED"
        detail = (r.stderr or r.stdout or f"exit {r.returncode}").strip()
    results.append((target[:-3] if target.endswith(".md") else target, status, detail,))
    return r.returncode


def page_name_from_filename(fn):
    """Dev-Index.md -> Dev/Index, Dev-Fixtures-TaskOpen.md -> Dev/Fixtures/TaskOpen"""
    stem = fn[:-3] if fn.endswith(".md") else fn
    parts = stem.split("-")
    title = parts.pop()
    return "/".join(parts + [title]) if parts else title


def sync_target(page, source, results):
    rc = write_page(page, source, results)
    print(f"[{status(rc):9s}] {page}" + (f"  -> {detail}" if (detail := results[-1][2]) else ""))
    return rc


def status(rc):
    return {0: "ok", 9: "PROBLEMS"}.get(rc, "FAILED")


def main():
    only = set(sys.argv[1:])
    results = []
    worst = 0

    libs = []
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name != "testenv"):
        page_file = d / f"{d.name}.md"
        if page_file.is_file():
            libs.append(d)

    for d in libs:
        if only and d.name not in only:
            continue
        lib_text = (d / f"{d.name}.md").read_text()
        name, files = frontmatter(lib_text)
        target_dir = name.rsplit("/", 1)[0] if name else "Library/rammelmueller"
        # library page itself
        worst = max(worst, sync_target(name or d.name, d / f"{d.name}.md", results))
        # shipped files (same folder level as the library page)
        for f in files:
            src = d / f
            if not src.is_file():
                print(f"[MISSING  ] {f} (listed in {d.name}.md frontmatter)")
                continue
            # files: entries carry their own suffix (.md, .plug.js, ...) — no
            # implicit .md append here, that would double up
            worst = max(worst, sync_target(f"{target_dir}/{f}", src, results))

    if not only or "REPO" in only or "all" in only:
        if (ROOT / "REPO.md").is_file():
            worst = max(worst, sync_target(REPO_TARGET[:-3], ROOT / "REPO.md", results))

    if not only or "all" in only:
        for src in sorted(PAGES_DIR.glob("*.md")):
            worst = max(worst, sync_target(page_name_from_filename(src.name), src, results))

    print()
    nproblems = sum(1 for _, s, _ in results if s == "PROBLEMS")
    nfailed = sum(1 for _, s, _ in results if s == "FAILED")
    print(f"Synced {len(results)} pages: "
          f"{len(results) - nproblems - nfailed} ok, {nproblems} with script problems, {nfailed} failed")
    if detail_blocks := [d for _, s, d in results if d]:
        for d in detail_blocks:
            print("---")
            print(d)
    sys.exit(0 if nfailed == 0 else 1)


if __name__ == "__main__":
    main()
