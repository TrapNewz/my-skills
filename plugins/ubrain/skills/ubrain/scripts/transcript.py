#!/usr/bin/env python3
"""Saves a Claude Code chat as a note: what the user wrote, what Claude answered, which tools ran.

    python3 -I transcript.py <brain folder> <Project> "<title>" [chat file]

Without a chat file it takes the one that was written to last. Running it again replaces its
own note and no other. Tool output is left out. Secrets and email addresses are blacked out,
as far as patterns can find them, so look the note over before it goes anywhere.
"""
import json, re, sys
from pathlib import Path

SECRETS = [re.compile(p, f) for p, f in [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S),
    (r"\b(gh[pousr]_|github_pat_|sk-|xox[abprs]-|glpat-|npm_|AIza)[A-Za-z0-9_\-]{12,}", 0),
    (r"\b(AKIA|ASIA)[A-Z0-9]{16}\b", 0),
    # Any short name with a long random part, the usual shape of a key
    (r"\b[A-Za-z]{2,12}[_\-](?:[A-Za-z]{2,8}[_\-])?(?=[A-Za-z]*\d)[A-Za-z0-9]{32,}\b", 0),
    (r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]*", 0),
    (r"(?i)(?<=bearer )[A-Za-z0-9._\-]{16,}", 0),
    (r"(?i)(?<=[?&]sig=)[^&\s\"')]+|(?<=[?&]signature=)[^&\s\"')]+|(?<=[?&]token=)[^&\s\"')]+", 0),
    (r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\b(\s*[:=]\s*)[\"']?[^\s\"',;`]{6,}", 0),
    (r"\b[A-Za-z0-9+/]{120,}={0,2}", 0),
]]
EMAIL = re.compile(r"\b[\w.+\-]+@[\w\-]+(\.[\w\-]+)*\.[A-Za-z]{2,}\b")
HARNESS = re.compile(r"<(system-reminder|task-notification|local-command-stdout|local-command-caveat)\b.*?</\1>", re.S)


def clean(text):
    for pattern in SECRETS:
        text = pattern.sub("[redacted]", text)
    return EMAIL.sub("[email]", text)


def words(content):
    """The text of a message, without what the program itself put around it."""
    if isinstance(content, list):
        parts = ["_(picture)_" if b.get("type") == "image" else b.get("text", "") for b in content if b.get("type") in ("text", "image")]
        content = "\n\n".join(parts)
    text = HARNESS.sub("", content or "")
    name = re.search(r"<command-name>(.*?)</command-name>", text, re.S)
    if name:
        given = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        text = f"{name[1].strip()} {given[1].strip() if given else ''}"
    return text.strip()


def said(line):
    """(who, text) for each thing someone said or did in this line of the chat file."""
    kind, message = line.get("type"), line.get("message") or {}
    if line.get("isSidechain") or line.get("isCompactSummary"):
        return
    if kind == "attachment":
        # Written while Claude was still working.
        note = line["attachment"]
        if note.get("type") == "queued_command" and (note.get("origin") or {}).get("kind") == "human":
            yield "You", words(note.get("prompt"))
    elif kind == "user" and not line.get("isMeta"):
        # Newer versions say who wrote it, older ones don't.
        if (line.get("origin") or {"kind": "human"}).get("kind") == "human" and not line.get("toolUseResult"):
            yield "You", words(message.get("content"))
    elif kind == "assistant":
        for block in message.get("content") or []:
            if block.get("type") == "text":
                yield "Claude", block["text"].strip()
            elif block.get("type") == "tool_use":
                about = (block.get("input") or {}).get("description", "")
                yield "Claude", f"- _tool:_ `{block.get('name')}` {about if isinstance(about, str) else ''}".rstrip()


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    brain, project, title = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    if not (brain / "brain.md").exists():
        sys.exit(f"{brain} is not a brain: it has no brain.md")
    chats = [Path(sys.argv[4])] if len(sys.argv) > 4 else list((Path.home() / ".claude/projects").glob("*/*.jsonl"))
    if not chats:
        sys.exit("No chat file here. This works in Claude Code only.")
    chat = max(chats, key=lambda p: p.stat().st_mtime)

    out, day, before, first, seen = [], None, None, None, set()
    with open(chat, encoding="utf-8") as lines:
        for raw in lines:
            try:
                line = json.loads(raw)
            except ValueError:
                continue
            time = line.get("timestamp") or ""
            if not time or line.get("uuid") in seen:
                continue
            seen.add(line.get("uuid"))
            for who, text in said(line):
                if not text:
                    continue
                if time[:10] != day:
                    day, before = time[:10], None
                    first = first or day
                    out.append(f"\n## {day}\n")
                if (who, time[11:16]) != before:
                    before = (who, time[11:16])
                    out.append(f"\n### {who} · {time[11:16]}")
                out.append(text if text.startswith("- _tool:_") else f"{text}\n")
    if not out:
        sys.exit(f"Nothing to save in {chat}")

    title = clean(title).replace('"', "'")
    # "-claude" keeps it apart from what a hook writes for the same chat.
    # brain.md can name a folder for them: "claude-transcripts: <folder>" at its top.
    wish = re.search(r"(?m)^claude-transcripts:[ \t]*[\"']?([^\"'\r\n]+)", (brain / "brain.md").read_text(encoding="utf-8"))
    folder = (brain / (wish[1].strip() if wish else "transcripts")).resolve()
    if brain.resolve() not in folder.parents:
        sys.exit("The folder for transcripts has to be inside the brain.")
    note = folder / f"{first}-{project}-{chat.stem[:8]}-claude.md"
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(f"""---
type: transcript
project: {project}
date: {first}
session: {chat.stem}
title: "{title}"
tags: [transcript]
---
# {title}
Project: [[{project}]]
Saved by Claude, not by a hook. Times are UTC. Tool output is left out, secrets and email addresses are redacted.
""" + clean(re.sub(r"\n{3,}", "\n\n", "\n".join(out))) + "\n", encoding="utf-8")
    print(f"{note}: {note.stat().st_size // 1024} KB, {first} to {day}")


main()
