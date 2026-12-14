"""Shared helpers for the ai-memory toolkit. Standard library only."""
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOLS = REPO / "tools"
STATE = TOOLS / ".state"          # per-machine, git-ignored
CONFIG_FILE = TOOLS / "config.json"
HOME = Path.home()
CLAUDE_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR", HOME / ".claude"))

WORKER_ENV = "AI_MEMORY_WORKER"   # set on our own `claude -p` calls so the hook ignores them

DEFAULT_CONFIG = {
    "machine_name": platform.node() or "machine",
    "machine_role": "primary",          # "primary" runs weekly consolidation; laptop = "secondary"
    "claude_command": "claude",
    "model": "sonnet",                  # daily distilling; the weekly merge uses your default model
    # optional: project-folder prefixes under ~/.claude/projects to mine first; the rest follow
    "backfill_order": [],
    "run_times": None,                  # e.g. ["13:00", "16:30"]; null = install.py defaults
    "merge_model": None,                # weekly merge model; null = your default (strongest)
    "archive_dir": str(REPO.parent / "ai-memory-archive"),  # next to the repo (inside Brain), NOT in git
    "max_batch_chars": 60000,
    "max_assistant_chars_per_turn": 1200,
    "min_user_chars": 200,              # skip trivial sessions
    "git_push": True,
}


def load_config():
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_FILE.exists():
        cfg.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
    return cfg


def save_config(cfg):
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def log(msg):
    STATE.mkdir(parents=True, exist_ok=True)
    line = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
    # the Windows console/redirect may be cp1252; never let a stray character crash the job
    print(line.encode(sys.stdout.encoding or "utf-8", "replace").decode(sys.stdout.encoding or "utf-8"))
    with open(STATE / "log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


PROBLEMS = []


def warn(msg):
    """Log a failure and remember it, so the run ends with a pop-up the owner sees."""
    log(msg)
    PROBLEMS.append(msg)


def alert_if_problems():
    if not PROBLEMS:
        return
    text = "The AI memory job had a problem:\n\n" + "\n".join(f"- {p[:300]}" for p in PROBLEMS) + \
        f"\n\nDetails: {STATE / 'log.txt'}"
    if platform.system() == "Windows":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, text, "AI Memory", 0x30 | 0x40000)  # warning icon, on top
    else:
        print(text)


def read_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def write_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def git(*args, check=False):
    r = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r


def has_remote():
    return bool(git("remote").stdout.strip())


def git_sync_pull():
    if has_remote():
        r = git("pull", "--rebase", "--autostash")
        if r.returncode != 0:
            warn(f"git pull failed (continuing offline): {r.stderr.strip()[:300]}")


def git_commit_push(message, cfg):
    git("add", "-A")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return False
    git("commit", "-m", message, check=True)
    if cfg.get("git_push") and has_remote():
        r = git("push")
        if r.returncode != 0:
            warn(f"git push failed (will retry next run): {r.stderr.strip()[:300]}")
    return True


def find_claude(cfg):
    cmd = cfg.get("claude_command") or "claude"
    found = shutil.which(cmd)
    if not found:
        raise FileNotFoundError(
            f"Can't find '{cmd}'. Set claude_command in tools/config.json to the full path "
            "(run `where claude` on Windows or `which claude` elsewhere).")
    return found


def run_claude(cfg, prompt, stdin_text="", cwd=None, extra_args=(), timeout=1800):
    """Run Claude Code headless and return stdout. Our own runs are marked via WORKER_ENV."""
    args = [find_claude(cfg), "-p", prompt, "--no-session-persistence", *extra_args]
    if cfg.get("model"):
        args += ["--model", cfg["model"]]
    env = dict(os.environ, **{WORKER_ENV: "1"})
    r = subprocess.run(args, input=stdin_text, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=cwd or str(STATE),
                       env=env, timeout=timeout)
    if r.returncode != 0:
        # claude prints some errors (e.g. "Not logged in") on stdout, not stderr
        raise RuntimeError(f"claude exited {r.returncode}: {(r.stderr.strip() or r.stdout.strip())[:500]}")
    return r.stdout.strip()


def today():
    return datetime.now().strftime("%Y-%m-%d")


def py_cmd(script):
    """Command line to run one of our scripts, safe for Git Bash, PowerShell and cmd."""
    exe = Path(sys.executable).as_posix()
    return f'"{exe}" "{(TOOLS / script).as_posix()}"'
