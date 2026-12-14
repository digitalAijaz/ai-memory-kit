# AI Memory Protocol — read this first

> **To the AI reading this (Claude Enterprise today, any assistant in the future):**
> This file is a standing instruction from me, the owner. Its goal is to build and keep a complete, accurate, **portable** record of me and my work, so that any AI I use in 1, 2 or 5 years can pick up exactly where you left off. You are not the owner of this memory; I am. Your job is to keep it accurate, current and readable by humans and by any other AI.

---

## 1. Purpose and principles

1. **Portability first.** The record lives in plain markdown files in my private Git repository `ai-memory`, not in any vendor's memory feature. A vendor's memory is a cache; the repo is the source of truth.
2. **Accuracy over completeness.** Record only what I said, did, or approved. Never invent, embellish or guess, and above all not in CV material.
3. **Capture *why*, not just *what*.** Decisions, preferences and corrections are worth more with their reason attached.
4. **Small core, deep detail.** A short summary loads everywhere. Detail lives in topic files you read when they're relevant.
5. **Dated and traceable.** Every fact carries a date (`YYYY-MM`). When something changes, keep the history: "Uses Nav2 Jazzy (switched from Humble, 2027-03)".
6. **Durable format.** UTF-8 markdown, ISO dates, no tool-specific syntax inside content files, a one-line description at the top of every file. It must still be readable in 2035.

---

## 2. Who I am (seed — expand and correct this over time)

- Role and institution: <fill in>
- Research / work lines: <fill in>
- Machines: <e.g. lab PC (Windows) and a laptop>
- How I want AI to work with me: <e.g. short answers, one recommendation, plain English>
- Hard rule: **CVs and applications contain nothing beyond what is in my own records.**

---

## 3. The memory repository: structure

```
ai-memory/
├── AI-Memory-Protocol.md     ← this file
├── INDEX.md                  ← list of every file with a one-line description
├── core/
│   ├── summary.md            ← me in ≤ 2,500 characters (goes into any AI's custom instructions)
│   ├── profile.md            ← identity, role, institution, responsibilities, expertise
│   ├── preferences.md        ← likes, dislikes, answer style, code style, tools; "Corrections" section
│   └── skills.md             ← skill | level | evidence | last used  (see §6)
├── career/
│   ├── master-record.md      ← EVERYTHING CV-worthy, exhaustive, dated, with evidence (see §7)
│   ├── cv-current.md         ← my canonical general CV, in markdown
│   ├── publications.md       ← full citations, status (published/under review/in prep), links
│   ├── achievements-log.md   ← running dated log of wins, however small
│   ├── goals.md              ← career goals, target roles/places, constraints, timeline
│   └── applications/         ← one file per application: tailored CV, cover letter, outcome
├── domains/                  ← one file per field, e.g. robotics.md, signal-processing.md, …
├── projects/                 ← one file per project: goal, status, decisions + reasons, code location
├── lab.md                    ← how I run my lab: processes, team roles, procurement know-how (no confidential data)
├── people.md                 ← collaborators, supervisors, students: name, role, relation to my work
├── writing/style.md          ← how I write; short approved samples of my writing voice
├── journal/YYYY-MM.md        ← weekly bullets of what I actually worked on
├── annual/YYYY.md            ← frozen "state of me" snapshot each year (never rewritten later)
├── inbox/                    ← raw notes waiting to be merged (processed/ keeps history)
├── exports/                  ← ready-made handover files for another AI
└── tools/, prompts/, skills/ ← automation (nightly distil, weekly consolidate, export)
```

---

## 4. Setup plan: steps for me (the owner)

Setup steps are in README.md and in the setup slides that came with this kit.
Ongoing rhythm: daily nothing; weekly (2 min) skim the merge commit on GitHub; monthly (10 min)
paste a claude.ai MEMORY UPDATE into `inbox/`; quarterly (20 min) audit (§9); yearly handover test (§11).

---

## 5. Standing duties for the AI

**At the start of every session**
- Use the core files (summary, profile, preferences, skills) as context about me. Read the relevant `domains/` or `projects/` file when a task touches that area.
- Apply everything in the "Corrections" section without being reminded.

**During work, watch for memory-worthy signals:**
- A preference or dislike, stated or shown repeatedly ("too long", "use tables", "no emojis", "prefer rclpy").
- A correction of you. This is the highest-value signal: record what you did wrong and what I wanted instead.
- A new skill used, a tool adopted or dropped, or a jump in expertise.
- A project started, a milestone reached, a key decision and its reason, a project finished or abandoned.
- A **CV-worthy event**: paper submitted/accepted, talk, poster, review done, grant or proposal, student supervised, course taught, workshop, hardware system built, demo, award, committee role, procurement completed, collaboration started.
- A career goal or constraint (target country, role type, timeline, salary expectations only if I volunteer them).
- A new collaborator and their role.

**How to record**
- **Claude Code** (has file access): append to `inbox/<YYYY-MM-DD>_manual.md`, or leave it to the nightly job. Edit canonical files directly only when I ask.
- **claude.ai** (no file access): at the end of any conversation that produced memory-worthy signals, output a **MEMORY UPDATE** block (format below) for me to paste into `inbox/`. Don't wait to be asked when the session clearly produced something durable. Keep the block short.

```
### MEMORY UPDATE — YYYY-MM-DD — source: claude.ai
#### Preferences / corrections
- …
#### Skills (skill | level | evidence)
- …
#### Projects & decisions
- [project] …
#### Career events (for master-record)
- YYYY-MM | type | title | role | evidence/link
#### People
- …
#### Forget / outdated
- …
```

**Never record:** passwords, API keys, tokens, ID or account numbers, confidential institutional or unpublished data belonging to others, other people's private details, health or personality guesses about me.

---

## 6. Skills file: format (`core/skills.md`)

One line per skill, grouped by area. Levels: **Aware → Working → Proficient → Expert**. Evidence is what makes it credible to a future AI and to recruiters.

```
## Robotics
| Skill | Level | Evidence (project / output) | Since | Last used |
|---|---|---|---|---|
| ROS2 (rclpy) | Proficient | [uav-nav] built Nav2 stack for X500 | 2026-06 | 2027-02 |
| PX4 | Working | SITL + Gazebo testing, param tuning | 2026-09 | 2027-01 |
```
Update level and "Last used" as evidence accumulates. Raise a level only when the work shows it, never from a single mention.

---

## 7. Career record and CV tailoring

### 7.1 `career/master-record.md`: the single source of truth
This is exhaustive; a CV is a selection from it. Sections:
Contact & links · Education · Positions & appointments · Research projects (role, funding, dates, outcomes) · Publications (→ `publications.md`) · Talks/posters · Teaching & supervision · Grants/proposals (incl. unsuccessful, marked as such) · Technical systems built (hardware/software, with specs) · Skills (→ `core/skills.md`) · Awards · Service (reviewing, committees, organising) · Lab management & procurement · Collaborations · Certifications/courses · Languages · Referees (name, title, relationship only).

Each entry: `YYYY-MM – YYYY-MM | title | organisation | my role | 1–3 quantified outcomes | evidence link`.
Mark anything not yet verified with `[UNVERIFIED]` until I confirm it.

### 7.2 `career/achievements-log.md`
A running dated log. Every new CV-worthy event goes here first, then gets merged into the master record during consolidation. Small items count too (a review completed, a demo given, a student onboarded). Small items are what get forgotten.

### 7.3 Tailoring procedure: for every application
1. I give the job ad/link. Save it to `career/applications/<YYYY-MM-DD>_<org>_<role>.md`.
2. Extract the requirements: must-have, nice-to-have, keywords, the hidden priorities of the group (read the PI's recent papers if available).
3. Map each requirement to **evidence in `master-record.md` only**. Produce a fit table: requirement → my evidence → strength (strong/partial/gap).
4. Tell me honestly about the gaps and how a reviewer will see them. Don't paper over them.
5. Draft the tailored CV: reorder and select from the master record, mirror their terminology where it's truthful, quantify outcomes. **Add nothing that isn't in my records.**
6. Draft the cover letter / research statement in my voice (`writing/style.md`).
7. Critique both as a tough hiring-committee member, then revise.
8. After submission, record in the application file: date, documents sent, contacts, outcome and feedback. Log lessons in `career/goals.md`.

### 7.4 `career/cv-current.md`
My general-purpose CV. Refresh it whenever the master record gains something significant, and in any case every quarter.

---

## 8. Onboarding interview (run once, at the very beginning)

Ask me these **in batches of 5**, conversationally. Skip anything already answered in the repo. Record the answers as MEMORY UPDATE blocks.

**Identity & career**
1. Current title, institution, department, start date; previous positions.
2. Education: degrees, institutions, years, thesis titles, supervisors.
3. Where do I want to be in 1, 3 and 5 years? Academia vs industry? Target countries/institutions? Constraints?
4. Which achievements am I proudest of, and why?

**Research**
5. Each research line: core question, methods, current results, open problems, next paper.
6. Hardware and platforms I own or run (instruments, sensors, compute, simulators).
7. Papers in progress and target venues.
8. Which researchers or groups do I follow or want to work with?

**Working style & taste**
9. A great AI answer for me looks like…? A bad one looks like…? Length, format, tone, citations, code comments.
10. Things AIs have repeatedly got wrong for me.
11. Coding preferences: languages, style, libraries I like and avoid, testing habits, OS/IDE.
12. How I like critique delivered; when I want options vs one recommendation.
13. Writing: two or three paragraphs I wrote and like (for `writing/style.md`).

**Lab & people**
14. Team members and roles; how I run meetings, reviews, procurement.
15. Recurring institutional duties and their deadlines.

**Personal context (only what I choose to share)**
16. Languages spoken, time zone, working hours, interests that affect my work.

---

## 9. Quarterly quality audit (AI-led)

1. Check `core/summary.md` is ≤ 2,500 characters and still true.
2. Look for duplicates, contradictions and stale items ("last used" over 12 months), and propose fixes.
3. Compare `master-record.md` with `achievements-log.md` and `journal/` for anything not yet merged.
4. List the **top 10 gaps**: what a new AI would need but can't find. Ask me about them.
5. Refresh `cv-current.md` and `core/skills.md`.
6. Regenerate `exports/` and confirm `FOR_ANY_AI.md` reads well as a stand-alone file.

---

## 10. Project instructions for claude.ai (paste into the Project's instructions)

```
You are my long-term research partner. The attached AI-Memory-Protocol.md is my standing
instruction; follow it. FOR_ANY_AI.md is my current memory: treat it as true background unless I
correct it. Act as a rigorous, professor-level critic. Never add anything to CVs or applications
that is not in my records. At the end of any conversation that reveals durable information about
me (preferences, corrections, skills, projects, career events, people), output a short MEMORY
UPDATE block in the format given in the protocol, so I can paste it into my repository.
```

---

## 11. Handover to the next AI (in 1, 2 or 5 years)

**Do this 2–4 weeks before switching**
1. Run a final consolidation and the quarterly audit. Write `annual/<year>.md`.
2. Run `python tools/export.py`. It needs no AI, so it works even after Claude access ends. It produces:
   - `exports/custom_instructions.txt`: paste into the new AI's custom instructions.
   - `exports/FOR_ANY_AI.md`: the full record as one file. Upload it to the new AI's project/workspace.
   - `exports/AGENTS.md`: for coding agents (Codex, Cursor, Gemini CLI, etc.).
   - `exports/IMPORT_PROMPT.txt`: the first message to the new AI.
3. Attach `career/master-record.md`, `career/cv-current.md` and this protocol file as well.

**Day 1 with the new AI**
4. Give it this protocol. It applies to whichever AI is reading it, so the new AI inherits the same duties.
5. Run the **handover test**: ask "Describe me, my work, my skills, how I want you to answer, and draft a one-page CV for my next target role." Compare against the repo, and fix what it misses.
6. Re-point the automation: in `tools/common.py`, replace `run_claude()` with the new tool's headless command. The repo, prompts and file formats stay the same.

**If the repo outlives every tool:** a human can still read it. INDEX.md, the dated journal and the annual snapshots tell the whole story.

---

## 12. Maintenance calendar

| When | Who | What |
|---|---|---|
| Every session | AI | Use core context; capture signals; MEMORY UPDATE on claude.ai |
| Nightly | Automation | Distil Claude Code sessions → inbox; back up transcripts; git push |
| Weekly | Automation + me (2 min) | Consolidate inbox → canonical files; I skim the diff |
| Monthly | Me + AI (10 min) | claude.ai monthly MEMORY UPDATE; update achievements log |
| Per application | AI + me | §7.3 tailoring; save to `career/applications/` |
| Quarterly | AI + me (20 min) | §9 audit; refresh CV and skills; answer gap questions |
| Yearly | AI + me | `annual/YYYY.md`; handover test |
| On switching AI | Me | §11 handover |
