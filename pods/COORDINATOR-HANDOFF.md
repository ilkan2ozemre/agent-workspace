# Coordinator handoff

The user asks the current coordinator to follow this file when they want a fresh one. There is only ever one coordinator. Do the parts in order.

**When:** after a finished round, or when the thread has lost track. Not because the context is filling up: compaction handles that, and a fresh thread starts about as full as a compacted one.

## 1. Reach a safe point

- Start nothing new. Finish the merge, test or note you are in the middle of. If that takes more than about 15 minutes, stop where it can be picked up and describe it in the handoff.
- Commit what is verified. Do not commit unverified work just to be tidy: list it instead.
- End your own background jobs, or list the ones that have to go on.
- Bring the files up to date: `BOARD.md` (Now line, finished work, pods), the topic notes, then `STATE.md`. Run `./ws check` and commit the documents, with `./ws docs save "<what changed>"` if `.workspace/docs.sh` exists.

## 2. Write the handoff

Write `pods/handoffs/<YYYY-MM-DD>-<HHMM>.md`, at most 5 KB. It holds only what a fresh coordinator cannot find in `STATE.md`, `BOARD.md`, the notes or Git. Point to those, do not repeat them.

Take commits, local changes and running jobs from commands, not from memory. If your context was compacted since the last handoff (it then starts with a summary of earlier work), also look for decisions and wishes of the user that your summary lost: if you can read this thread's earlier messages (in T3 Code `t3_thread_read`, `messages` view, `maxCharsPerItem` 400), page back to the last handoff or until you have what you need. Open no notes, reports or source for the handoff.

1. **Next steps,** in the order agreed with the user, each with why and what it waits for.
2. **The user's decisions** that are in no file yet: approvals, refusals, limits, how much you may do without asking. Quote them where the wording matters.
3. **Open with the user:** questions they have not answered, things you promised, and what they are to try next (folder, command, what to look at).
4. **Running workers:** pod and name, thread id or how to reach them, what they will hand in and what you planned to do with it.
5. **Half done:** local changes in each repository with whose they are, what is tested and what is not, and the exact next command.
6. **Do not repeat:** what failed or was rejected since the last handoff and is in no note, with the reason.

Write "none" where a part is empty. Mark what you could not check as TBC.

## 3. Start the new coordinator

If you can start a new top-level thread, do it (in T3 Code `t3_thread_launch`, without a `workspaceStrategy`), with the title `<project> | Coordinator <DD-MM-YYYY>` and your own model and settings. Use this message with the real path filled in. If you cannot, or it fails, give the user the message to paste into a new thread.

> You are the new coordinator and take over from an earlier thread. Read `STATE.md`, `MAP.md`, `BOARD.md` and `<path of the handoff>`, in that order.
>
> Then check the handoff against the machine, with short output: `git log --oneline -5` and `git status --short | head -20` in each repository, `./ws pod check`, that the files and branches it names exist, and the newest message of each worker listed under "Running workers". If that part says none, list and read no threads, even if the handoff names some elsewhere. If `.workspace/docs.sh` exists, this folder is no Git repository: use `./ws docs log --oneline -5` and `./ws docs status --short` for the documents. Where they differ, the machine is right.
>
> Do no other checks now. Whether a build is current, a branch still merges or the tests passed is checked right before the step that needs it, so before you tell the user to try something. Open no notes, reports, source or old threads yet: read them when the step you are on needs them.
>
> Answer the user in at most 15 lines: where things stand, every difference you found, what is open with them, and the step you would take next. Until they answer, change nothing, start no worker and merge nothing.
>
> The earlier coordinator forwards what running workers send it. Answer those workers directly from then on.

## 4. Step back

- Give the user the link to the new thread, if you started it, and the path of the handoff. Nothing else is needed from them.
- From now on you are not the coordinator. Edit, start, merge and commit nothing, even if a notice asks for it.
- Completion notices, failures and messages of workers you started may still come to you. Forward each one word for word to the new thread (in T3 Code with `t3_thread_send`), or ask the user to if you cannot, and do nothing else with it.
