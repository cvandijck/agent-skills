---
name: wrap-up
description: "Close a session: record what it settled but did not write down, leave nothing unpushed, and name the next step. Use when the owner ends the session or says to wrap up."
---

# Wrap up

The next session sees only the repository and GitHub. Make sure it loses nothing this session settled.

## 1. Harvest

Read the whole conversation, the summary of any compacted part included, and list every:

- **decision**: a choice the owner made or agreed to;
- **finding**: something learned about the code, the tools or the domain, with its evidence;
- **open question**;
- **follow-up**: work named but not done, including anything promised for "later" or "next";
- **rule**: a way of working the owner asked for.

A compacted part survives only as its summary. When the summary is thin, tell the owner which stretch it covers.

Done when every exchange of the session has been read for these.

## 2. Check each against the record

Look for each item where a future session would find it: commits, pull request descriptions and comments, issues and their comments, `CHANGELOG.md`, the docs, `docs/adr/`, `GLOSSARY.md`, `AGENTS.md` and the skills. A chat message is not a record.

Done when every item is marked *recorded* (with where) or *unrecorded*.

## 3. Propose

Show the owner one table of the unrecorded items: the item, its destination and the draft text. The documents named below are the repository's own; where one is missing, use what the repository has in its place. Destinations:

- a comment on the issue or pull request it belongs to;
- a new issue, filed as `needs-refinement` with what is known (see `docs/agents/issue-tracker.md`);
- an ADR or glossary entry (see `docs/agents/domain.md`);
- a change to `AGENTS.md`, a skill of this repository or a doc, on its own branch with a pull request;
- a change to a `way-of-working` skill, which reaches every project: a pull request on `cvandijck/agent-skills`, not an edit of the installed copy. When this session can't reach that repository, give the owner the text to take there;
- drop, with the reason.

## 4. Record

Write the items the owner approves, in the words they approve. End every GitHub comment and issue with the Claude Code footer.

## 5. Check the work

- Every branch this session touched: no uncommitted changes, no unpushed commits. Push, or tell the owner what is left and why.
- Every pull request this session opened or changed: checks passing, or the failure reported.

## 6. Hand over

End with the opening line for the next session, picked by the rules in `${CLAUDE_PLUGIN_ROOT}/skills/next/SKILL.md`.
