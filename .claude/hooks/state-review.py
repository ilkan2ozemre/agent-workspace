#!/usr/bin/env python3
"""Makes an agent review what it adds to STATE.md: does it belong there, or in a note?

PreToolUse (Edit, Write, Bash) keeps a copy of the file when the call names it. PostToolUse and PostToolUseFailure compare the file
with that copy and hand the agent its new sentences with the test to apply. Comparing the file itself catches shell and script edits
too, and leaves out edits made by the user or another session. Reads, deletions and re-wrapped lines say nothing.
There is no size limit on purpose: size does not tell where a line belongs.
"""
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATE = os.environ.get("STATE_REVIEW_FILE") or os.path.join(ROOT, "STATE.md")
COPIES = os.path.join(tempfile.gettempdir(), f"state-review-{os.getuid() if hasattr(os, 'getuid') else 'user'}")
SHOWN = 25  # sentences, so that filling in the file for the first time does not repeat all of it

REVIEW = """Review what you just wrote to STATE.md. New or changed sentences:

{new}

Decide for each one:
- It stays only if a fresh session would get the goal, the approach, a rule, or the current conclusion on a topic wrong without it. \
A short defining line belongs here, whatever the file's size.
- It goes to the topic's note in notes/ if it reports a run, gives a measurement's detail, says how something was found or works, \
or backs up a conclusion the file already states. ./ws notes lists them; a new note starts with a title and a line "Answers: ...". \
Leave at most the conclusion and the note's name here.
- If a line here already covers the topic, rewrite that line instead of adding one beside it, and delete what the new text makes out of date.

Fix what fails now. In your final message, tell the user in one line what you kept here and what went to a note. \
If these sentences already passed this review, carry on."""


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def sentences(text):
    """The text's sentences in order, with wrapped lines joined and list markers dropped."""
    blocks, open_block = [], False
    for line in text.splitlines():
        s = line.strip()
        if not s or set(s) <= set("|-: "):
            open_block = False
        elif open_block and not re.match(r"([-*]|\d+\.)\s|[#|]", s):
            blocks[-1] += " " + s
        else:
            blocks.append(re.sub(r"^([-*]|\d+\.)\s+", "", s))
            open_block = s[0] not in "#|"
    return [p for b in blocks for p in ([b] if b[0] == "|" else re.split(r"(?<=[.!?])\s+", b))]


def main():
    call = json.load(sys.stdin)
    if "STATE.md" not in json.dumps(call.get("tool_input", {})):
        return
    event = call["hook_event_name"]
    copy = os.path.join(COPIES, re.sub(r"\W", "_", call.get("tool_use_id") or call["session_id"]))
    if event == "PreToolUse":
        os.makedirs(COPIES, mode=0o700, exist_ok=True)
        with open(copy, "w", encoding="utf-8") as f:
            f.write(read(STATE))
        return
    if not os.path.exists(copy):
        return
    before = set(sentences(read(copy)))
    os.remove(copy)
    new = [s for s in sentences(read(STATE)) if s not in before]
    if not new:
        return
    lines = ["> " + (s if len(s) <= 220 else s[:217] + "...") for s in new[:SHOWN]]
    if len(new) > SHOWN:
        lines.append(f"> ... and {len(new) - SHOWN} more")
    text = REVIEW.format(new="\n".join(lines))
    if event == "PostToolUse":
        print(json.dumps({"decision": "block", "reason": text}))
    else:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


if __name__ == "__main__":
    main()
