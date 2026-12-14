# ai-memory: a memory of you that Claude keeps up to date by itself

Plain markdown files in your own **private** GitHub repo. Every Claude Code session you finish is
summarised automatically; once a week the notes are merged into tidy files about you (profile,
preferences, skills, projects, master CV record). Every new Claude Code session reads them, so Claude
starts out knowing you. Any other AI (ChatGPT, Gemini, a new Claude account) can read them later.

This repo is a **template**. Do not clone it directly: Claude makes your own private copy (Step 6).
The setup slides that came with this kit show every step in detail. This file is the short version.

## What you need

- Windows 10 (version 1809 or newer) or Windows 11, 64-bit, at least 4 GB RAM, internet
- A Claude plan that includes Claude Code (Pro, Max, Team or Enterprise)
- A free GitHub account
- Your CV as a PDF

## Part 1: you install and sign in (PowerShell, one line at a time)

1. Open PowerShell (Start, type PowerShell, Enter).
2. Install Python, Git and GitHub CLI, then close and reopen PowerShell:
   ```powershell
   winget install -e --id Python.Python.3.11
   winget install -e --id Git.Git
   winget install -e --id GitHub.cli
   ```
3. Install Claude Code, close and reopen PowerShell, sign in, test:
   ```powershell
   irm https://claude.ai/install.ps1 | iex
   claude
   claude -p "say ok"
   ```
   (`claude` opens the sign-in; type `/exit` when signed in. The last line must answer ok.)
4. Sign in to GitHub: `gh auth login` (GitHub.com, HTTPS, Yes, Login with a web browser).

## Part 2: Claude does the rest (paste each prompt into Claude Code)

Start Claude Code in your user folder: `cd $HOME`, then `claude`. Paste a prompt, replace the
parts in `<angle brackets>` with your own details, press Enter. Claude asks before it runs a
command: read it, then choose Yes.

5. **Back up:**
   > Make a backup copy of my Claude Code folder (.claude in my user folder) into a new folder named claude-backup-<today's date> in my user folder. Tell me where it is and how big it is.
6. **Your private repo from this template:**
   > Set up my AI memory repo. 1) Set my global git name to "<Your Name>" and email to "<your email>". 2) Check that GitHub CLI is signed in with gh auth status. 3) In my user folder run: gh repo create ai-memory --private --template digitalAijaz/ai-memory-kit --clone. If the cloned folder is empty, wait one minute and pull again. 4) Show me the folders in it and confirm on GitHub that the repo is private.
7. **Your CV:**
   > Copy my CV from "<full path to your CV PDF>" into a new folder inbox\my-cv inside my ai-memory folder. Do not change the file. Show me the folder.
8. **Switch on the automation:**
   > In my ai-memory folder run: python tools\install.py --role primary --times <13:00,16:30> --dry-run. Explain in plain words what it will change. Wait for my OK, then run the same command without --dry-run and confirm the Windows task AI-Memory exists with its next run time.
9. **Read old chats, first merge:**
   > In my ai-memory folder run python tools\nightly.py --backfill in the background and tell me when it finishes. Then run python tools\consolidate.py and summarise what it wrote in core\ and career\.
10. **Check:** type `/exit`, start `claude` again, and ask: *What do you know about me?* Correct anything
    wrong by telling Claude, for example: *In core\profile.md change ... to ..., then commit and push.*

**Second PC (laptop):** do Part 1 there, then:
> Clone my private repo https://github.com/<your GitHub user>/ai-memory into my user folder. Then run python tools\install.py --role secondary --times <21:00> --dry-run, explain it, wait for my OK, run it for real, then run python tools\nightly.py --backfill in the background.

## Importing from ChatGPT (optional)

- **Memories and instructions (you copy, Claude saves):** copy ChatGPT's saved memories (Settings >
  Personalization > Memory > Manage), both custom-instruction boxes, and its answer to "Write out
  everything you know about me, my work and my preferences as markdown bullets". Then:
  > Save the text below exactly as a new file inbox\<today's date>_chatgpt-memory.md in my ai-memory folder: <paste here>
- **Full chat history:** in ChatGPT, Settings > Data controls > Export data; download the zip from the
  email into Documents\chatgpt-export (never into ai-memory). Then:
  > My ChatGPT export zip is in Documents\chatgpt-export. In my ai-memory folder run python tools\import_chatgpt.py on it with --dry-run and tell me how many chats and Claude calls it needs. Wait for my OK, then run it for real in the background. If it stops, run it again: it continues where it stopped.
- **Then merge:**
  > In my ai-memory folder run python tools\consolidate.py, then show me what changed in core\preferences.md and career\master-record.md.

## Day to day

- Nothing. Use Claude Code as normal. Say "remember that ..." to save something on purpose.
- Weekly (2 min): ask Claude *Show me what the last consolidate commit changed in my memory.*
- A pop-up appears if a job fails. Ask Claude: *Read tools\.state\log.txt in my ai-memory folder, tell me what failed and fix it.*

## Cautions

- Keep your ai-memory repo **private**. Never commit passwords or keys.
- Check your institute's AI and data policy before storing work notes in a personal repo.
- Old Claude Code transcripts (`.claude\projects` in your user folder) are plain text; do not upload them.

## Files

`core/` (loaded into every session), `career/`, `domains/`, `projects/`, `people.md`, `lab.md`,
`writing/`, `journal/`, `inbox/` (waiting notes), `exports/` (files for other AIs), `tools/`,
`prompts/`, `skills/`. Standing rules for any AI: `AI-Memory-Protocol.md`.
