---
name: improve-skill
description: "Change one of the owner's own skills, or add one, through a pull request on cvandijck/agent-skills, from within any project. Use when the owner wants a skill of a `cvandijck` marketplace plugin, such as `way-of-working`, to behave differently, or wants a new skill there."
argument-hint: "[skill] [what should change]"
---

# Improve a skill

The source of the owner's skills is `cvandijck/agent-skills`. Make the change there, in a clone of its own, and leave the project this session works on as it is. The installed copy of a skill, under `~/.claude/plugins/`, is read-only: the next update overwrites it.

## 1. Settle the change

Name the skill and what it should do differently. Take both from the owner's request, and fill gaps from this session: what the skill did, and what the owner corrected. When the request is empty, propose the change this session points to and wait for the owner's yes. Ask only when two readings would lead to different skills.

Done when you can state, in one sentence each, what the skill does now and what it will do.

## 2. Get the source

- **Cloud session** (`CLAUDE_CODE_REMOTE` is `true`): attach `cvandijck/agent-skills` with push access, using the session's `add_repo` tool, and clone it as that tool says. If it is already cloned, use that clone.
- **The owner's computer**: `gh repo clone cvandijck/agent-skills "$(mktemp -d)/agent-skills"`.

When neither works, stop. Tell the owner what is missing, and give them the text of the change so it isn't lost.

In the clone, read `README.md`: its "Change a skill" and "Add a plugin" sections are the procedure for steps 3 and 4. Then find the skill under `plugins/*/skills/`. A skill that isn't there belongs to someone else's plugin or to a project; say where it comes from, and let the owner decide.

Look at the open pull requests (`gh api repos/cvandijck/agent-skills/pulls`). When one already changes the same plugin, both would raise the same version: tell the owner, and ask whether to add to that branch or wait for its merge.

Otherwise start a new branch from the latest `main`.

## 3. Make the change

Edit the source, not a copy of the installed version, which may be older. Read the whole skill first, so the change replaces the rule it supersedes instead of contradicting it. When the skill `mattpocock-skills:writing-for-agents` is available, follow it.

Skills reach every project, and the repository is public. Write the rule in general terms, and keep this project's name, code and data out of the skill, the commits and the pull request.

Search the other skills and the README for what the change makes wrong, and correct it too.

Done when the skill does what step 1 states and nothing in the repository contradicts it.

## 4. Release it as a pull request

Raise the plugin's version and regenerate the manifests as the README says. Commit, then run `make check` and `make check-versions`; both must pass. Push the branch and open the pull request with `gh api repos/cvandijck/agent-skills/pulls`, which works in local and cloud sessions. Its description says what the skill did, what it does now and why.

The owner merges: merging is the release.

## 5. Report

Give the owner the pull request's link, the change in one or two sentences, and the new version. Say that projects get it at their next plugin update after the merge. On the owner's computer, delete the temporary clone once the branch is pushed. Then return to what the session was doing.
