#!/usr/bin/env python3
"""Reads BOARD.md, the board of the workers.

./ws pod              who works on what
./ws pod <n> <name>   everything the worker <name> on POD #<n> has to follow: the top, the global rules, the pod and its brief
./ws pod log          every assignment so far, oldest first, from the names of the briefs
./ws pod names        names already used, never to be given again
./ws pod check        does every pod that is taken load without an error

It refuses a brief whose section "## Read first" names no note as notes/<group>/<name>.md or has no line "Tools: <paths>" or "Tools: none, because ...".
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "BOARD.md"
ARCHIVE = ROOT / "pods/briefs"
BRIEF = r"pod-(\d+)-([a-z0-9]+)-(.+)"  # the file name: pod, name of the worker, task


class Fault(Exception):
    pass


def command(word):
    """Is it a command at the top of the project, such as ws?"""
    return (ROOT / word).is_file() and os.access(ROOT / word, os.X_OK)


def unread(brief):
    """What the brief fails to give the worker to read, as text for the coordinator, or None."""
    part = re.search(r"(?ms)^## Read first\s*$(.*?)(?=^## |\Z)", brief)
    if not part:
        return 'has no section "## Read first"'
    named = re.findall(r"notes/[\w-]+/[\w./-]+\.md", part[1])
    lost = [n for n in named if not (ROOT / n).is_file()]
    if lost:
        return f"names {', '.join(lost)}, which does not exist"
    if not named and not re.search(r"(?mi)^[-*]?\s*\**Notes:\**\s*none, because \S", part[1]):
        return 'names no note as notes/<group>/<name>.md. ./ws find <word> finds them. If there is none yet, write "Notes: none, because ..."'
    line = re.search(r"(?m)^[-*]?\s*\**Tools:\**\s*(.+)$", part[1])
    if not line:
        return 'has no line "Tools:" in "## Read first". notes/TOOLS.md has every tool'
    if re.match(r"none, because \S", line[1], re.I):
        return None
    paths = [w for t in re.findall(r"`([^`]+)`", line[1]) for w in t.split() if ("/" in w or command(w)) and not re.search(r"[<=]", w)]
    lost = [p for p in paths if not (Path(p).expanduser() if p[0] == "~" else ROOT / p).exists()]
    if lost:
        return f"names the tool {', '.join(lost)}, which does not exist. Give paths from the top of the project"
    return None if paths else 'gives no path in its line "Tools:". Without a tool it says "Tools: none, because ..."'


def briefs():
    """(date, pod, name, task) of every brief, oldest first."""
    found = [(p.parent.name, *re.fullmatch(BRIEF, p.stem).groups()) for p in ARCHIVE.glob("*/pod-*.md") if re.fullmatch(BRIEF, p.stem)]
    return sorted(found, key=lambda b: (b[0], int(b[1]), b[2]))


def board():
    text = BOARD.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^(?=## )", text)
    return parts[0].rstrip(), parts[1:]


def holders():
    """{pod: name or None} as the lines at the top say."""
    return {int(n): name or None for n, name in re.findall(r"(?m)^- POD #(\d+)(?: \(([^)]+)\))?", board()[0])}


def load(n, name=None):
    """What the worker on POD #n has to follow. Without a name: whoever holds it."""
    top, parts = board()
    rules = [p for p in parts if p.startswith("## Global rules")]
    pods = [p for p in parts if re.match(rf"## POD #{n}(?!\d)", p)]
    lines = re.findall(rf"(?m)^- POD #{n}(?!\d).*$", top)
    if len(rules) != 1 or len(pods) != 1 or len(lines) != 1:
        raise Fault(f"BOARD.md needs one Global rules section, one line and one section for POD #{n}.")
    held = [re.match(r"(?:- |## )POD #\d+ \(([^)]+)\)", s) for s in (lines[0], pods[0])]
    held = [h[1] if h else None for h in held]
    if held[0] != held[1]:
        raise Fault(f"BOARD.md gives POD #{n} to {held[0]} at the top and to {held[1]} in its section.")
    if not held[0]:
        raise Fault(f"POD #{n} is open: nobody is assigned to it. Your brief is in pods/briefs/ if you had one.")
    name = name or held[0]
    if held[0].lower() != name.lower():
        raise Fault(f"POD #{n} belongs to {held[0]}, not to {name}. Do not follow its brief.")
    if not re.fullmatch(r"[A-Za-z0-9]+", name):
        raise Fault(f"The name {name} of POD #{n} has to be one word of letters and digits.")
    links = re.findall(r"\]\((pods/briefs/[^)]+\.md)\)", pods[0])
    if len(links) != 1:
        raise Fault(f"POD #{n} needs exactly one link to a brief in pods/briefs/, it has {len(links)}.")
    brief = ROOT / links[0]
    if not brief.is_file():
        raise Fault(f"The brief {links[0]} does not exist.")
    parts = re.fullmatch(BRIEF, brief.stem)
    if not parts:
        raise Fault(f"The brief {links[0]} has to be called pod-<n>-<name>-<task>.md, in lower case.")
    if (int(parts[1]), parts[2]) != (n, name.lower()):
        raise Fault(f"POD #{n} ({held[0]}) links to a brief of another pod or worker: {links[0]}. Do not follow it.")
    text = brief.read_text(encoding="utf-8")
    fault = unread(text)
    if fault:
        raise Fault(f"The brief {links[0]} {fault}.")
    folder = f"pods/work/pod-{n}/{parts[2]}-{parts[3]}"
    report = links[0].replace("pods/briefs/", "pods/reports/", 1)[:-3]
    head = f"You are POD #{n} ({held[0]}). Main folder: {ROOT}. Work folder: {folder}/. Branch: pod/{brief.stem[4:]}. Report folder: {report}/.\n"
    return "\n\n".join([head, top, rules[0].rstrip(), pods[0].rstrip(), f"# Your brief ({links[0]})\n\n{text.rstrip()}"])


def main(args):
    git = ROOT / ".git"
    if git.is_file() and "/worktrees/" in git.read_text(encoding="utf-8"):
        sys.exit("This is a worktree, its board is an old copy. Run ./ws pod in the main folder of the project.")
    if not args:
        return print(board()[0])
    if args == ["names"]:
        return print("\n".join(sorted({b[2] for b in briefs()})) or "none yet")
    if args == ["log"]:
        return print("\n".join(f"{date} | POD #{n} ({name.capitalize()}) | {task.replace('-', ' ')}" for date, n, name, task in briefs()) or "none yet")
    if args == ["check"]:
        faults, held = [], holders()
        if not held:
            faults.append("BOARD.md has no line for any pod")
        for n, name in held.items():
            try:
                load(n)
            except Fault as fault:
                if name or "is open" not in str(fault):
                    faults.append(str(fault))
        return sys.exit("\n".join(faults)) if faults else print("PASS every pod that is taken loads")
    if len(args) != 2 or not args[0].isdigit():
        sys.exit(__doc__)
    try:
        print(load(int(args[0]), args[1].strip("()")))
    except Fault as fault:
        sys.exit(f"{fault} Tell the coordinator.")


if __name__ == "__main__":
    main(sys.argv[1:])
