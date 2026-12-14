"""One-time import of a ChatGPT data export into the memory inbox.

  python tools/import_chatgpt.py <export.zip or unzipped folder> --dry-run   # count only, no AI calls
  python tools/import_chatgpt.py <export.zip or unzipped folder>             # distil into inbox/
  python tools/import_chatgpt.py <...> --limit 3                             # cap Claude calls (test)

Reads conversations*.json from the export, keeps only the text of the main branch of each
chat, distils it with the same prompt as the daily job and appends the result to
inbox/<date>_chatgpt-history.md. Safe to re-run: finished chats are remembered in
tools/.state/chatgpt_done.json, so an interrupted import continues where it stopped.
The weekly merge then sorts the facts into the right files.
"""
import argparse
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (REPO, STATE, alert_if_problems, git_commit_push, load_config, log,  # noqa: E402
                    read_json, run_claude, today, warn, write_json)
from nightly import DISTILL_PROMPT, batches  # noqa: E402

DONE = STATE / "chatgpt_done.json"
NOTE = ("These are ChatGPT conversations, not Claude Code sessions. In them, ASSISTANT is "
        "ChatGPT. Apply the same rules to the USER.\n\n")


def load_conversations(src):
    src = Path(src)
    out = []
    if src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src) as z:
            for n in z.namelist():
                if Path(n).name.startswith("conversations") and n.endswith(".json"):
                    out += json.loads(z.read(n).decode("utf-8"))
    else:
        for f in sorted(src.rglob("conversations*.json")):
            out += json.loads(f.read_text(encoding="utf-8"))
    if not out:
        raise FileNotFoundError(f"No conversations*.json found in {src}")
    return out


def text_of(msg):
    parts = (msg.get("content") or {}).get("parts") or []
    return "\n".join(p for p in parts if isinstance(p, str)).strip()


def dialogue(conv, max_assistant):
    """Text of the chat's main branch (the one shown in ChatGPT), oldest first."""
    mapping, node, turns, user_chars = conv.get("mapping") or {}, conv.get("current_node"), [], 0
    while node and node in mapping:
        msg = mapping[node].get("message") or {}
        role, t = (msg.get("author") or {}).get("role"), text_of(msg)
        if t and role == "user":
            turns.append(f"USER: {t}")
            user_chars += len(t)
        elif t and role == "assistant":
            turns.append(f"ASSISTANT: {t[:max_assistant]}{' …[truncated]' if len(t) > max_assistant else ''}")
        node = mapping[node].get("parent")
    turns.reverse()
    head = f"### ChatGPT chat {str(conv.get('id', ''))[:8]} | {conv.get('title') or 'untitled'}"
    return head + "\n" + "\n".join(turns), user_chars


def self_test():
    conv = {"id": "abc12345xyz", "title": "T", "current_node": "c", "mapping": {
        "a": {"message": None, "parent": None},
        "b": {"message": {"author": {"role": "user"}, "content": {"parts": ["I prefer short answers"]}}, "parent": "a"},
        "x": {"message": {"author": {"role": "assistant"}, "content": {"parts": ["old branch"]}}, "parent": "b"},
        "c": {"message": {"author": {"role": "assistant"}, "content": {"parts": ["OK", {"image": 1}]}}, "parent": "b"}}}
    text, n = dialogue(conv, 1200)
    assert text.endswith("USER: I prefer short answers\nASSISTANT: OK"), text
    assert "old branch" not in text and n == 22
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("export", nargs="?", help="ChatGPT export .zip or unzipped folder")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.export:
        ap.error("give the path to the export .zip or folder")
    cfg = load_config()
    done = set(read_json(DONE, []))
    todo = []
    for conv in load_conversations(a.export):
        cid = str(conv.get("id") or conv.get("conversation_id") or conv.get("create_time"))
        if cid in done:
            continue
        text, user_chars = dialogue(conv, cfg["max_assistant_chars_per_turn"])
        if user_chars < cfg["min_user_chars"]:
            done.add(cid)  # trivial chat
            continue
        todo.append((cid, text, cid))
    n_batches = sum(1 for _ in batches(todo, cfg["max_batch_chars"]))
    print(f"{len(todo)} chats to import, about {n_batches} Claude calls")
    if a.dry_run:
        return
    instruction, calls = NOTE + DISTILL_PROMPT.read_text(encoding="utf-8"), 0
    for batch in batches(todo, cfg["max_batch_chars"]):
        if a.limit and calls >= a.limit:
            break
        joined = "\n\n".join(t for _, t, _ in batch)
        try:
            res = run_claude(cfg, "Follow the INSTRUCTIONS section of the input exactly.",
                             stdin_text=f"=== INSTRUCTIONS ===\n{instruction}\n\n=== CONVERSATIONS ===\n{joined}")
            calls += 1
        except Exception as e:
            warn(f"ChatGPT import stopped, re-run to continue: {e}")
            break
        if res and res.strip().upper() != "NONE":
            inbox = REPO / "inbox" / f"{today()}_chatgpt-history.md"
            new = not inbox.exists()
            with open(inbox, "a", encoding="utf-8") as f:
                f.write((f"# ChatGPT history import {today()}\n\n" if new else "") + res.strip() + "\n\n")
        done.update(cid for _, _, cid in batch if cid is not None)
        write_json(DONE, sorted(done))
        print(f"  call {calls}/{n_batches} done")
    write_json(DONE, sorted(done))
    git_commit_push(f"chatgpt import: {today()}", cfg)
    log(f"chatgpt import: {calls} calls, {len(done)} chats done")


if __name__ == "__main__":
    try:
        main()
    finally:
        alert_if_problems()
