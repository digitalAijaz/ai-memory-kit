"""Build vendor-neutral exports in exports/ (pure Python, no AI needed — works
even after you've stopped paying for Claude).

  exports/FOR_ANY_AI.md                 everything, one file: upload to a ChatGPT Project,
                                        Gemini Gem, a new Claude account, etc.
  exports/custom_instructions.txt       core/summary.md only: paste into a custom-instructions box
  exports/AGENTS.md                     summary + preferences for coding agents (Codex, Cursor,
                                        Claude Code, Gemini CLI read AGENTS.md)
  exports/IMPORT_PROMPT.txt             first message to paste into the new AI
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import REPO, today  # noqa: E402

ORDER = ["core/summary.md", "core/profile.md", "core/preferences.md", "core/skills.md",
         "career/goals.md", "career/master-record.md", "career/publications.md",
         "writing/style.md", "lab.md", "people.md"]


def read(rel):
    p = REPO / rel
    return p.read_text(encoding="utf-8").strip() if p.exists() else ""


def section(rel):
    body = read(rel)
    return f"\n\n---\n<!-- file: {rel} -->\n\n{body}" if body else ""


def main():
    out = REPO / "exports"
    out.mkdir(exist_ok=True)

    full = [f"# Portable memory of the owner — exported {today()}\n",
            "This file describes one person: who they are, how they work, what they like and "
            "dislike, and their projects. Treat it as background context about the user.\n"]
    for rel in ORDER:
        full.append(section(rel))
    for folder in ["domains", "projects"]:
        for p in sorted((REPO / folder).glob("*.md")):
            full.append(section(f"{folder}/{p.name}"))
    annual = sorted((REPO / "annual").glob("*.md"))
    for p in annual:
        full.append(section(f"annual/{p.name}"))
    journals = sorted((REPO / "journal").glob("*.md"))[-3:]  # last 3 months only
    for p in journals:
        full.append(section(f"journal/{p.name}"))
    (out / "FOR_ANY_AI.md").write_text("".join(full) + "\n", encoding="utf-8")

    summary = read("core/summary.md")
    (out / "custom_instructions.txt").write_text(summary + "\n", encoding="utf-8")

    agents = ["# AGENTS.md — personal context for coding agents\n", summary,
              "\n\n" + read("core/preferences.md"), "\n\n" + read("core/skills.md")]
    (out / "AGENTS.md").write_text("".join(agents) + "\n", encoding="utf-8")

    (out / "IMPORT_PROMPT.txt").write_text(
        "I'm attaching FOR_ANY_AI.md, a memory file another AI assistant built about me over "
        "the past year from our work together. Please read all of it. Then:\n"
        "1) Save the durable facts to your memory about me (role, preferences, corrections, "
        "domains, active projects).\n"
        "2) Tell me in 10 bullets what you now understand about how I want you to work with me.\n"
        "3) List anything that looks outdated or contradictory so I can confirm it.\n",
        encoding="utf-8")
    print(f"exports written to {out}")


if __name__ == "__main__":
    main()
