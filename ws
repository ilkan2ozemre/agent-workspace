#!/usr/bin/env python3
"""The one command of this workspace. Its parts are in .workspace/.

./ws find <word>...    was it tried, is it there: searches tools, notes, documents, reports, briefs and source
./ws notes [group]     the notes of a group, or of all, with what each answers
./ws tools             every tool with one line: this makes notes/TOOLS.md
./ws check             do the map, notes, links, tool list and board still fit the project
./ws pod [...]         who works on what, and what one worker has to follow
./ws docs [...]        the history of the documents, in a folder that holds several repositories

./ws <command> --help says more. Which of them exist depends on how the workspace was installed.
"""
import os
import sys
from pathlib import Path

PARTS = Path(__file__).resolve().parent / ".workspace"
COMMANDS = {"find": ("find.py",), "notes": ("find.py", "--notes"), "tools": ("find.py", "--tools"), "check": ("check.py",), "pod": ("pod.py",), "docs": ("docs.sh",)}


def main(args):
    if not args or args[0] not in COMMANDS:
        sys.exit(__doc__)
    file, *first = COMMANDS[args[0]]
    if not (PARTS / file).is_file():
        sys.exit(f"./ws {args[0]} is not installed here: .workspace/{file} does not exist.")
    if args[1:] in (["-h"], ["--help"]):
        first = []
    program = "bash" if file.endswith(".sh") else sys.executable
    os.execvp(program, [program, str(PARTS / file), *first, *args[1:]])


if __name__ == "__main__":
    main(sys.argv[1:])
