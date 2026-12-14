"""One-time setup on each machine (PC and laptop). Safe to re-run.

  python tools/install.py --role primary      # on the PC that does weekly consolidation
  python tools/install.py --role secondary    # on the laptop
  add --dry-run to see what would change, --no-schedule to skip the scheduled task

What it does:
  1. Keeps Claude Code transcripts for 10 years instead of the default 30 days
     (cleanupPeriodDays in ~/.claude/settings.json)
  2. Adds a SessionEnd hook that queues each finished session for distilling
  3. Adds an import block to ~/.claude/CLAUDE.md so every Claude Code session
     starts with your summary, profile and preferences
  4. Installs a /remember skill for "remember this" moments
  5. Creates the per-machine config and a daily scheduled task (Windows Task
     Scheduler; prints a cron line on macOS/Linux)
"""
import argparse
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CLAUDE_DIR, CONFIG_FILE, DEFAULT_CONFIG, HOME, REPO, STATE,  # noqa: E402
                    TOOLS, load_config, save_config)

START, END = "<!-- ai-memory:start -->", "<!-- ai-memory:end -->"
KEEP_DAYS = 3650


def import_path(p):
    """@import path for CLAUDE.md: ~-relative when inside home, spaces escaped."""
    p = Path(p)
    try:
        s = "~/" + p.relative_to(HOME).as_posix()
    except ValueError:
        s = p.as_posix()
    return s.replace(" ", "\\ ")


def claude_md_block():
    r = import_path(REPO)
    return f"""{START}
## Who I am — portable memory (maintained automatically in {REPO.as_posix()})
@{r}/core/summary.md
@{r}/core/profile.md
@{r}/core/preferences.md
@{r}/core/skills.md

More detail lives in `{r}/domains/` (one file per field) and `{r}/projects/` (one file per
project), CV material in `{r}/career/`; `{r}/INDEX.md` lists them and
`{r}/AI-Memory-Protocol.md` holds my standing rules (read it when tailoring a CV or handling memory). Read the relevant file when a task touches that field or
project. Don't edit files in that folder yourself unless I ask — a nightly job updates them
from our sessions. If I say "remember …", use the /remember skill.
{END}"""


def backup(path):
    if path.exists():
        b = path.with_name(path.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}")
        shutil.copy2(path, b)
        return b


def patch_settings(dry):
    path = CLAUDE_DIR / "settings.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    changes = []
    if int(data.get("cleanupPeriodDays", 30)) < KEEP_DAYS:
        data["cleanupPeriodDays"] = KEEP_DAYS
        changes.append(f"cleanupPeriodDays -> {KEEP_DAYS}")
    hook = {"type": "command", "command": Path(sys.executable).as_posix(),
            "args": [(TOOLS / "queue_session.py").as_posix()], "timeout": 5}
    groups = data.setdefault("hooks", {}).setdefault("SessionEnd", [])
    groups[:] = [g for g in groups if not any(
        "queue_session.py" in json.dumps(h) for h in g.get("hooks", []))]
    groups.append({"hooks": [hook]})
    changes.append("SessionEnd hook -> queue_session.py")
    if not dry:
        CLAUDE_DIR.mkdir(parents=True, exist_ok=True)
        b = backup(path)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        if b:
            changes.append(f"backup: {b.name}")
    return changes


def patch_claude_md(dry):
    path = CLAUDE_DIR / "CLAUDE.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    block = claude_md_block()
    if START in text and END in text:
        pre, rest = text.split(START, 1)
        post = rest.split(END, 1)[1]
        new = pre + block + post
    else:
        new = (text.rstrip() + "\n\n" if text.strip() else "") + block + "\n"
    if not dry and new != text:
        backup(path)
        path.write_text(new, encoding="utf-8")
    return ["~/.claude/CLAUDE.md import block"]


def install_skill(dry):
    src = REPO / "skills" / "remember" / "SKILL.md"
    dst = CLAUDE_DIR / "skills" / "remember" / "SKILL.md"
    body = src.read_text(encoding="utf-8").replace("{{REPO}}", REPO.as_posix())
    if not dry:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(body, encoding="utf-8")
    return ["/remember skill"]


# Defaults when --times is not given. Pick times when the PC is usually ON.
# The job is idempotent, so a missed time simply runs when the PC is on/awake again.
TIMES = {"primary": ["13:00", "16:30"], "secondary": ["21:00"]}


def schedule(dry, role, times=None):
    exe = Path(sys.executable)
    nightly = TOOLS / "nightly.py"
    times = times or TIMES[role]
    if platform.system() == "Windows":
        STATE.mkdir(parents=True, exist_ok=True)
        cmd_file = STATE / "run_nightly.cmd"
        if not dry:
            cmd_file.write_text(
                f'@echo off\r\ncd /d "{REPO}"\r\n"{exe}" "{nightly}" >> "{STATE / "nightly_out.txt"}" 2>&1\r\n',
                encoding="utf-8")
        triggers = ",".join(f"(New-ScheduledTaskTrigger -Daily -At '{t}')" for t in times)
        ps = (
            "$ErrorActionPreference='Stop';"
            "foreach($n in 'AI-Memory daily','AI-Memory at logon','AI-Memory nightly'){"
            " Unregister-ScheduledTask -TaskName $n -Confirm:$false -ErrorAction SilentlyContinue };"
            f"$a=New-ScheduledTaskAction -Execute '{cmd_file}';"
            # StartWhenAvailable = run a missed time once the PC is on; battery flags matter on the laptop
            "$s=New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries "
            "-DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 12);"
            f"Register-ScheduledTask -TaskName 'AI-Memory' -Action $a -Trigger @({triggers}) -Settings $s -Force | Out-Null")
        if dry:
            return [f"scheduled task 'AI-Memory' daily at {', '.join(times)} (+ catch-up when missed)"]
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
        ok = r.returncode == 0
        return [f"AI-Memory task at {', '.join(times)}: {'created' if ok else 'FAILED ' + (r.stderr or r.stdout).strip()}"]
    cron = " ".join(f"{t[3:]} {t[:2]}" for t in times[:1])
    line = f'{cron} * * * cd "{REPO}" && "{exe}" "{nightly}" >> "{STATE}/nightly_out.txt" 2>&1'
    return [f"Add this to `crontab -e`:\n    {line}"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role", choices=["primary", "secondary"], required=True)
    ap.add_argument("--name", help="machine name used in inbox filenames (default: hostname)")
    ap.add_argument("--times", help="daily run times, e.g. 13:00,16:30 (when this PC is usually on)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-schedule", action="store_true")
    a = ap.parse_args()
    dry = a.dry_run

    cfg = load_config()
    cfg["machine_role"] = a.role
    if a.name:
        cfg["machine_name"] = a.name
    if a.times:
        cfg["run_times"] = [t.strip() for t in a.times.split(",")]
        assert all(len(t) == 5 and t[2] == ":" for t in cfg["run_times"]), "use HH:MM, e.g. 13:00,16:30"
    for k, v in DEFAULT_CONFIG.items():
        cfg.setdefault(k, v)
    if not shutil.which(cfg["claude_command"]):
        print("! `claude` not on PATH for Python. After install, set claude_command in "
              f"{CONFIG_FILE} to the full path from `where claude`.")
    if not dry:
        STATE.mkdir(parents=True, exist_ok=True)
        save_config(cfg)

    if not (REPO / ".git").exists() and not dry:
        subprocess.run(["git", "init", "-q"], cwd=REPO)

    report = []
    report += patch_settings(dry)
    report += patch_claude_md(dry)
    report += install_skill(dry)
    if not a.no_schedule:
        report += schedule(dry, a.role, cfg.get("run_times"))
    print(("DRY RUN — nothing changed\n" if dry else "Installed:\n") +
          "\n".join(f"  - {r}" for r in report))
    print("\nNext: run  python tools/nightly.py --backfill  once to mine your existing sessions.")


if __name__ == "__main__":
    main()
