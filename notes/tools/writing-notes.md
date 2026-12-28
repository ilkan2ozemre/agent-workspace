# Writing a note

Answers: what a note looks like, when to start a new one and when to split one.

A note is one topic, and its name says which: `login-timeout.md`, not `findings-3.md`. Names are unique across all groups, so a note can be named without its folder. Search with `./ws find` first: if a note on the topic exists, change that one.

```markdown
# Login fails after ten minutes

Answers: why sessions end early, what was ruled out, how to reproduce it.

**Now:** the proxy drops idle connections after 600 s. Repaired in `src/net/keepalive.ts`, on by default.

## Evidence
What was run, the exact command, the numbers.

## Ruled out
What it is not, and how we know.

## Open
What is TBC and the test that would settle it.
```

- The conclusion comes first. A reader who stops after three lines has the answer.
- When the conclusion changes, rewrite it where it stands. Git keeps the old text.
- Split a note when it answers two questions that are asked at different times.
- Dead ends are worth as much as repairs. They are what the next session would otherwise try again.
