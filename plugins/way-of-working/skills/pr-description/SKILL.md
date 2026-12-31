---
name: pr-description
description: "Write a pull request's description so the owner sees its scope and impact before opening the diff: settings, behavior, and the files, classes and functions that changed. Use when opening a pull request, when a push changes what its description says, or when the owner asks for a better one."
---

# Pull request description

The description is the owner's **map** of the change: after reading it they know what was built, where it lives and what it affects. The diff has the details.

Write these sections, in this order. Follow the repository's own pull request template or documented sections where it has them, and add "What changed" to those.

## Summary

One to three sentences on how the change addresses the issue's Why, ending with `Closes #<issue>`. Without an issue, give the Why itself.

## What changed

Work from the whole diff against the base branch. Use the parts that apply, each under its own `###` heading:

- **Settings**: a table of every configuration variable, command-line option and dependency that is added, changed or removed, with its old and new default and what it does. Always complete: these reach whoever runs the project.
- **Behavior**: what a user or caller notices, and anything that breaks for them, with what they must do.
- **How it works**: a few sentences, only when the change brings a mechanism that the file names don't explain.
- **Code**: a table with one row per source file, or per group of files that changed for the same reason. Mark new, moved and removed files. Name the main classes and functions added or changed, and say in one line what each is for now.
- **Tests and docs**: one line on each.

Keep it an overview: private helpers, mechanical edits and line-by-line changes stay in the diff. A small change needs only a sentence or a few bullets here, without headings.

Done when every changed file is covered by a row, a group or a line, and every setting in the diff is in the table.

## Done when

The issue's Done when criteria as a checklist, or your own short ones without an issue. Tick what is met, with a short note on how it was checked. Leave the rest unticked and say why.

## Beyond the issue

What the change does that the issue did not ask for, and decisions taken along the way. Leave it out when there is nothing.

## Keep it current

After a push that makes the description wrong or incomplete, such as a review fix that adds a setting or moves a class, update it to describe the pull request as it now stands.
