"""Claude Code SessionEnd hook. Must finish in well under 1.5 s, so it only
records which transcript to process later. The nightly job does the real work."""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import STATE, WORKER_ENV  # noqa: E402


def main():
    if os.environ.get(WORKER_ENV):
        return  # our own distilling run; never queue it
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tp = data.get("transcript_path")
    if not tp:
        return
    STATE.mkdir(parents=True, exist_ok=True)
    rec = {
        "transcript_path": tp,
        "session_id": data.get("session_id"),
        "cwd": data.get("cwd"),
        "ended": datetime.now().isoformat(timespec="seconds"),
    }
    with open(STATE / "queue.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # a hook must never break the user's session
