# Setup, once

For the agent that sets this project up. The user says: "Follow SETUP.md." Delete this file at the end.

1. **Merge what was there.** For every file ending in `.new`, merge it into the file beside it and delete it. Existing rules win over the template's. If the project had a `CLAUDE.md`, move its rules into `AGENTS.md` and leave the one line `@AGENTS.md` in it.
2. **Look before you ask.** Read the README, the build files, the folder structure and the last 30 commits. List every existing document with one line on what it holds.
3. **Ask the user** only what the files do not answer, all at once: the goal and what "done" looks like, what must never break, the checks every change passes, who commits and pushes, what was tried and failed, and what a newcomer always gets wrong.
4. **Fill in** every FILL IN in `AGENTS.md`, `STATE.md`, `MAP.md` and, if it is there, `BOARD.md`. Write only what the files or the user said. Leave out a line that has no content yet, and mark guesses TBC. Set `TOOL_FOLDERS` at the top of `.workspace/find.py` to the folders that hold this project's scripts.
5. **Sort the old documents.** Rename the groups in `notes/` and their rows in `notes/INDEX.md` to fit the project. Move each finding, decision and how-to into the note of its topic, with an `Answers:` line. Move, never copy, and show the user the list of moves before you make them. Documents written for users of the project stay where they are and get a row in `MAP.md`.
6. **Remove the doubles.** Search for facts that stand in two files, keep the one the table in `AGENTS.md` names, and replace the other with the file's name.
7. **Check.** `./ws tools > notes/TOOLS.md`, then `./ws check` until it says PASS. Then start a fresh session, or a subagent that has seen nothing, give it three real questions about the project and only `MAP.md` to start from, and repair the rows that lead it wrong.
8. Delete this file, show the user what changed, and commit if they agree.
