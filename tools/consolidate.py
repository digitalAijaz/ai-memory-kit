"""Weekly job (primary machine only): merge inbox notes into the canonical
memory files with Claude, archive the inbox, regenerate exports, commit + push.

Usage:
  python consolidate.py           # normal run
  python consolidate.py --force   # run even on a machine set to "secondary"
"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (REPO, git_commit_push, git_sync_pull, load_config, log,  # noqa: E402
                    run_claude, today)
import export  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = load_config()
    if cfg.get("machine_role") != "primary" and not a.force:
        log("consolidate: secondary machine, skipping (use --force to override)")
        return
    run(cfg)
    from datetime import datetime
    from common import STATE
    (STATE / "last_consolidate.txt").write_text(datetime.now().isoformat(timespec="seconds"))


def run(cfg):
    git_sync_pull()
    # loose notes plus whole folders (e.g. the Pro-account export); processed/ is the archive
    inbox = sorted(p for p in (REPO / "inbox").iterdir()
                   if (p.is_file() and p.suffix == ".md") or (p.is_dir() and p.name != "processed"))
    if not inbox:
        log("consolidate: inbox empty")
        export.main()
        git_commit_push(f"exports: {today()}", cfg)
        return

    prompt = (REPO / "prompts" / "consolidate.md").read_text(encoding="utf-8")
    prompt += "\n".join(f"- inbox/{p.name}/ (folder: read every file in it)" if p.is_dir()
                        else f"- inbox/{p.name}" for p in inbox)
    # The long prompt goes through stdin: safer than a multi-line argument on Windows.
    # the merge edits the master record: use merge_model (null = account default), not the cheap daily model
    summary = run_claude(
        dict(cfg, model=cfg.get("merge_model")), "Carry out the curator task described in the input.", stdin_text=prompt,
        cwd=str(REPO), timeout=3600,
        extra_args=["--permission-mode", "acceptEdits",
                    "--allowedTools", "Read,Edit,Write,Glob,Grep"])
    log("consolidate summary:\n" + summary)

    dest = REPO / "inbox" / "processed" / today()[:7]
    dest.mkdir(parents=True, exist_ok=True)
    for p in inbox:
        shutil.move(str(p), str(dest / p.name))

    export.main()
    git_commit_push(f"consolidate: {today()}\n\n{summary[:1500]}", cfg)


if __name__ == "__main__":
    main()
