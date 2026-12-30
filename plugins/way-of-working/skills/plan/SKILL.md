---
name: plan
description: "Plan a new app or a large new part of one with the owner, from idea to backlog: goal, risks, a clickable mock when it has a UI, a written plan, and the split into issues. Use when the owner wants to plan or start work too large for one issue, or wants to work out its UI and UX before building."
---

# Plan

Take an idea to a backlog the owner stands behind. Building starts after this skill ends.

For one issue, grill and refine that issue instead.

## Grill at the high level

Grilling runs through every step below: the owner makes the choices, in the step where each comes up. Call the Skill tool for `mattpocock-skills:grilling` and `mattpocock-skills:domain-modeling` at the start.

- Ask **one question per message**, with the options, your recommendation and its downside, and wait for the answer. This replaces the rounds of the grilling skill.
- Ask what is **high level**: a choice that changes the scope, what the user sees or does, how the work splits, or something costly to undo, such as a file format or where the work runs.
- **Park the rest.** A choice that stays inside one issue goes on a list for that issue, and is settled when the issue is refined to `ready`.
- Look up facts yourself, and leave alone what an issue, an ADR or the glossary already settles.

The repository's own rules, in `AGENTS.md` and the documents it names, win where they differ.

## 1. Goal and scope

Read what is already decided: the issue, related issues, the ADRs and the code this builds on. Then grill on who it is for, what they can do at the end, what the first version leaves out, and which later direction it must leave room for.

Done when you can state the goal, the first version and what is out of scope in a few sentences, and the owner agrees with them.

## 2. Risks

List what could make the idea fail or change its shape: a library that may not do it, size, speed, accuracy, privacy. Try each one out in throwaway code, with data as large and as messy as the real thing. Bring the owner the findings that force a choice.

Done when every risk is tested, or accepted by the owner as open.

## 3. Mock

Only for work with a UI. Follow [MOCK.md](MOCK.md). The mock comes before the plan and the issues, because the owner's reactions to it change both.

Done when the owner has approved the mock in words.

## 4. Plan

Write one document the owner can read in a few minutes: the goal, the decisions with their reasons, the findings from step 2, a link to the mock, what is out of scope, and what stays open. Grill on the high-level choices that are still open first, so that the plan holds decisions, not proposals.

Done when the owner has approved the plan. Record decisions that outlive it as ADRs and glossary entries.

## 5. Issues

Split the plan into **vertical slices**: each one works and can be checked on its own, and fits one session and one pull request. Cut so that several can be built at the same time, and put a shared base they all need first. Show the owner the split, with for each issue its title, what it delivers and what blocks it, and grill on the order and on what could drop out.

Once the owner approves the split, create the issues:

- a parent issue with the goal and links to the plan and the mock, and the others as its sub-issues, with native blocked-by links;
- in each, the decisions that concern it, the part of the mock it builds, and its parked choices as open questions;
- status `needs-refinement`. Each is refined to `ready` shortly before it is built, when the issues before it have shown what they changed.

Done when every decision in the plan and every screen in the mock belongs to an issue or is out of scope.

## 6. Hand over

Give the owner the links to the plan, the mock and the parent issue, and name the first issues to refine: the ones nothing blocks.

When a later decision changes the plan, change the mock, the plan and the issues it touches together, so that they keep saying the same.
