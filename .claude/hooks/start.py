#!/usr/bin/env python3
"""What every new session is told first: read the state and the map, and which groups of notes there are.

It holds no facts. The groups come from notes/INDEX.md at each start, so change that file. ./ws check runs it and reports when it fails.
Input: the hook's JSON, of which only "source" counts (startup, clear, compact, resume, fork)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    try:
        source = json.load(sys.stdin).get("source")
    except (ValueError, AttributeError):
        source = None
    index = (ROOT / "notes/INDEX.md").read_text(encoding="utf-8")
    groups = re.findall(r"(?m)^\| \[[^\]]+\]\(([^)/]+)/\) \| (.+?) \|[ \t]*$", index)
    if not groups:
        sys.exit("notes/INDEX.md has no table of groups")
    if source not in ("resume", "fork"):  # those sessions still have them
        print(f"Read STATE.md and MAP.md {'again' if source == 'compact' else 'now'}, before the task. They are in {ROOT}.")
        if source == "compact" and (ROOT / "BOARD.md").exists():
            print("If you are a worker on a pod, run ./ws pod <n> <name> again too.")
    print("Groups of notes, listed with ./ws notes <group>:")
    print("\n".join(f"- notes/{name}/: {what}" for name, what in groups))
    print('Before you write anything down, follow "Recording results" in AGENTS.md. Finish with ./ws check.')


if __name__ == "__main__":
    main()
