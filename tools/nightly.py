"""Nightly job (run on every machine):
  1. back up raw Claude Code transcripts to archive_dir (outside git)
  2. distill new conversation turns into inbox/<date>_<machine>.md with Claude
  3. snapshot any changed Claude Code auto-memory files into the inbox
  4. commit + push

Usage:
  python nightly.py               # process queued + any new/grown transcripts
  python nightly.py --backfill    # same, explicitly over ALL existing transcripts (first run)
  python nightly.py --no-distill  # only archive (no Claude calls)
  python nightly.py --limit 5     # cap number of Claude calls (testing)
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CLAUDE_DIR, REPO, STATE, git_commit_push, git_sync_pull,  # noqa: E402
                    alert_if_problems, load_config, log, read_json, run_claude, today,
                    warn, write_json)

PROCESSED = STATE / "processed.json"      # {transcript_path: lines_done}
MEMHASH = STATE / "automemory_hashes.json"
DISTILL_PROMPT = (REPO / "prompts" / "distill.md")


def priority(p, order):
    """Index of the first project-folder prefix in `order` that matches; unmatched go last."""
    return next((i for i, pre in enumerate(order) if p.parent.name.startswith(pre)), len(order))


def transcripts(order=(), only=None):
    root = CLAUDE_DIR / "projects"
    if not root.exists():
        return []
    out = []
    for p in root.glob("*/*.jsonl"):
        n = p.name
        if ".orphaned-" in n or ".superseded-" in n:
            continue
        if only and not p.parent.name.startswith(only):
            continue
        out.append(p)
    return sorted(out, key=lambda p: (priority(p, order), p.stat().st_mtime))


def text_of(content, max_chars=None, is_user=False):
    if isinstance(content, str):
        t = content
    elif isinstance(content, list):
        parts = []
        for b in content:
            if isinstance(b, dict) and b.get("type") == "text":
                parts.append(b.get("text", ""))
        t = "\n".join(parts)
    else:
        t = ""
    t = t.strip()
    if is_user and (t.startswith("<command-") or t.startswith("<local-command") or
                    t.startswith("Caveat: The messages below")):
        return ""
    if max_chars and len(t) > max_chars:
        t = t[:max_chars] + " …[truncated]"
    return t


def extract(path, start_line, cfg):
    """Return (dialogue_text, user_chars, total_lines) for lines after start_line."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    turns, user_chars, cwd = [], 0, None
    for raw in lines[start_line:]:
        try:
            rec = json.loads(raw)
        except Exception:
            continue
        if rec.get("isSidechain") or rec.get("isMeta"):
            continue
        cwd = cwd or rec.get("cwd")
        msg = rec.get("message") or {}
        kind = rec.get("type")
        if kind == "user":
            t = text_of(msg.get("content"), is_user=True)
            if t:
                user_chars += len(t)
                turns.append(f"USER: {t}")
        elif kind == "assistant":
            t = text_of(msg.get("content"), cfg["max_assistant_chars_per_turn"])
            if t:
                turns.append(f"CLAUDE: {t}")
    header = f"### Session {path.stem[:8]} | project: {cwd or path.parent.name}"
    return header + "\n" + "\n".join(turns), user_chars, len(lines)


def archive(path, cfg):
    dest = Path(cfg["archive_dir"]) / path.parent.name / path.name
    try:
        if not dest.exists() or dest.stat().st_size != path.stat().st_size:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    except Exception as e:
        warn(f"archive failed for {path}: {e}")


def split(key, text, n, limit):
    """Long sessions become several parts (none is dropped); only the last part carries n,
    so a session counts as done only after its last part is distilled."""
    if len(text) <= limit:
        return [(key, text, n)]
    header = text.split("\n", 1)[0]
    parts = [text[i:i + limit] for i in range(0, len(text), limit)]
    return [(key, (p if k == 0 else f"{header} (part {k + 1}/{len(parts)})\n{p}"),
             n if k == len(parts) - 1 else None) for k, p in enumerate(parts)]


def batches(items, limit):
    cur, size = [], 0
    for item in items:
        for key, text, n in split(*item, limit):
            if cur and size + len(text) > limit:
                yield cur
                cur, size = [], 0
            cur.append((key, text, n))
            size += len(text)
    if cur:
        yield cur


def harvest_automemory(inbox_parts):
    hashes = read_json(MEMHASH, {})
    root = CLAUDE_DIR / "projects"
    for f in root.glob("*/memory/*.md") if root.exists() else []:
        body = f.read_text(encoding="utf-8", errors="replace")
        h = hashlib.sha256(body.encode()).hexdigest()
        key = str(f)
        if hashes.get(key) != h:
            hashes[key] = h
            inbox_parts.append(
                f"## Claude Code auto-memory snapshot: {f.parent.parent.name}/{f.name}\n\n{body.strip()}\n")
    write_json(MEMHASH, hashes)


def merge_due(now, last):
    """Weekly merge at the first run on a Friday (primary PC).
    If a Friday was missed (PC off), catch up on the next run 7+ days after the last merge."""
    if last.date() == now.date():
        return False
    return now.weekday() == 4 or (now - last).days >= 7


def maybe_consolidate(cfg):
    """On the primary machine, run the weekly merge when merge_due() says so."""
    if cfg.get("machine_role") != "primary":
        return
    from datetime import datetime
    stamp = STATE / "last_consolidate.txt"
    try:
        last = datetime.fromisoformat(stamp.read_text().strip())
    except Exception:
        last = datetime.min
    if not merge_due(datetime.now(), last):
        return
    import consolidate
    try:
        consolidate.run(cfg)
        stamp.write_text(datetime.now().isoformat(timespec="seconds"))
    except Exception as e:
        warn(f"weekly merge failed, will retry next run: {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backfill", action="store_true")
    ap.add_argument("--no-distill", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--project", help="only transcripts whose project folder starts with this")
    ap.add_argument("--no-merge", action="store_true", help="skip the weekly merge check")
    a = ap.parse_args()
    cfg = load_config()
    git_sync_pull()

    processed = read_json(PROCESSED, {})
    queue = STATE / "queue.jsonl"
    queued = set()
    if queue.exists():
        for line in queue.read_text(encoding="utf-8").splitlines():
            try:
                queued.add(str(Path(json.loads(line)["transcript_path"])))
            except Exception:
                pass

    # Every known transcript is checked; files that grew are processed from where we stopped.
    todo = []
    paths = {str(p): p for p in transcripts(cfg.get("backfill_order", ()), a.project)}
    for q in queued if not a.project else ():
        if q not in paths and Path(q).exists():
            paths[q] = Path(q)
    for key, p in paths.items():
        archive(p, cfg)
        done = processed.get(key, 0)
        text, user_chars, n = extract(p, done, cfg)
        if n <= done:
            continue
        if user_chars < cfg["min_user_chars"]:
            processed[key] = n  # trivial; mark done
            continue
        todo.append((key, text, n))

    inbox_parts = []
    harvest_automemory(inbox_parts)

    calls = 0
    if not a.no_distill and todo:
        instruction = DISTILL_PROMPT.read_text(encoding="utf-8")
        for batch in batches(todo, cfg["max_batch_chars"]):
            if a.limit and calls >= a.limit:
                break
            joined = "\n\n".join(t for _, t, _ in batch)
            try:
                out = run_claude(
                    cfg, "Follow the INSTRUCTIONS section of the input exactly.",
                    stdin_text=f"=== INSTRUCTIONS ===\n{instruction}\n\n=== CONVERSATIONS ===\n{joined}")
                calls += 1
            except Exception as e:
                warn(f"distill failed, will retry next run: {e}")
                break
            if out and out.strip().upper() != "NONE":
                inbox_parts.append(out.strip() + "\n")
            for key, _, n in batch:
                if n is not None:
                    processed[key] = n
            write_json(PROCESSED, processed)
    write_json(PROCESSED, processed)

    if inbox_parts:
        inbox = REPO / "inbox" / f"{today()}_{cfg['machine_name']}.md"
        new_file = not inbox.exists()
        with open(inbox, "a", encoding="utf-8") as f:
            if new_file:
                f.write(f"# Inbox {today()} from {cfg['machine_name']}\n\n")
            f.write("\n".join(inbox_parts) + "\n")
    if queue.exists() and not a.project:
        queue.unlink()
    changed = git_commit_push(f"nightly: {today()} {cfg['machine_name']}", cfg)
    if not a.no_merge:
        maybe_consolidate(cfg)
    log(f"nightly done: {len(todo)} sessions pending, {calls} distill calls, "
        f"{len(inbox_parts)} inbox entries, committed={changed}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        warn(f"daily job crashed: {e!r}")
    finally:
        alert_if_problems()
