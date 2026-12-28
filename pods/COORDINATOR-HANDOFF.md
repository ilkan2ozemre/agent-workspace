# Coordinator handoff

The user asks the current coordinator to follow this file when they want a fresh one. There is only ever one coordinator. Do the parts in order.

**When:** after a finished round, or when the session has lost track. Not because the context is filling up: compaction handles that, and a fresh session starts about as full as a compacted one.

## 1. Reach a safe point

- Start nothing new. Finish the merge, test or note you are in the middle of. If that takes more than about 15 minutes, stop where it can be picked up and describe it in the handoff.
- Commit what is verified. Do not commit unverified work just to be tidy: list it instead.
- End your own background jobs, or list the ones that have to go on.
- Bring the files up to date: `BOARD.md` (Now line, finished work, pods), the topic notes, then `STATE.md`. Run `./ws check` and commit the documents, with `./ws docs save "<message>"` if `.workspace/docs.sh` exists.

## 2. Write the handoff

Write `pods/handoffs/<YYYY-MM-DD-HHMM>.md`, at most 5 KB. It holds only what a fresh coordinator cannot find in `STATE.md`, `BOARD.md`, the notes or Git. Point to those, do not repeat them.

Take commits, local changes and running jobs from commands, not from memory. If your context was compacted since the last handoff, also look for decisions and wishes of the user that your summary lost. Open no notes, reports or source for the handoff.

1. **Next steps,** in the order agreed with the user, each with why and what it waits for.
2. **The user's decisions** that are in no file yet: approvals, refusals, limits, how much you may do without asking. Quote them where the wording matters.
3. **Open with the user:** questions they have not answered and things you promised.
4. **Running workers:** pod and name, how to reach them, what they will hand in and what you planned to do with it.
5. **Half done:** local changes with whose they are, what is tested and what is not, and the exact next command.
6. **Do not repeat:** what failed or was rejected since the last handoff and is in no note, with the reason.

Write "none" where a part is empty. Mark what you could not check as TBC.

## 3. Start the new coordinator

Give the user this message with the real path filled in, to paste into a new session. If you can start one yourself, do that and give them the link.

> You are the new coordinator and take over from an earlier session. Read `STATE.md`, `MAP.md`, `BOARD.md` and `<path of the handoff>`, in that order.
>
> Then check the handoff against the machine, with short output: `git log --oneline -5`, `git status --short | head -20`, `./ws pod check`, and that the files and branches it names exist. If `.workspace/docs.sh` exists, this folder is no Git repository: use `./ws docs log` and `./ws docs status` for the documents, and `git` inside each repository the handoff names. Where they differ, the machine is right. Open no notes, reports or source yet: read them when the step you are on needs them.
>
> Answer the user in at most 15 lines: where things stand, every difference you found, what is open with them, and the step you would take next. Until they answer, change nothing, start no worker and merge nothing.

## 4. Step back

- From now on you are not the coordinator. Edit, start, merge and commit nothing, even if a notice asks for it.
- Results of workers you started may still come to you. Pass each one on word for word, or tell the user to, and do nothing else with it.
