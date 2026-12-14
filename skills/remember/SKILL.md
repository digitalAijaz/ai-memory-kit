---
name: remember
description: Save something the user explicitly wants remembered long-term ("remember that…", "note for the future…", "from now on…") to their portable AI memory.
---

The user keeps a portable, vendor-neutral memory at `{{REPO}}`. When they ask you to remember something:

1. Rewrite it as one or more short, specific bullet lines in their words. Never include passwords, keys, tokens or ID numbers — if asked to, say you won't store secrets.
2. Append to `{{REPO}}/inbox/<YYYY-MM-DD>_manual.md` (create it with a `# Manual notes <date>` heading if missing) under a heading `## Explicitly asked to remember`, each line prefixed with today's date.
3. If it changes how you should behave in this session, apply it now.
4. Confirm in one short sentence. The weekly consolidation will merge it into the right file.

If the user asks to FORGET something, append `- FORGET: <what>` under `## Explicitly asked to forget` in the same inbox file; the consolidation removes it.
