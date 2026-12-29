---
name: stage-4-review
description: Judge whether a change that you did not make is built right, and is the right thing.
argument-hint: "A ticket, or what it is about"
disable-model-invocation: true
---

# Review

Read the ticket with its comments, what it links to, and its branch. Read what its author says about the change last: it is a claim, not a fact.

Take the diff against the target branch, and let two or more agents with a fresh context look at it, apart from each other, so that one question does not hide the other:

- **Verification: Is it built right?** Against the project's decisions, specifications and conventions, and for general faults, security and efficiency concerns, and `codebase-design` practices.
- **Validation: Is it the right thing?** Against what the ticket wants, its "Done when", and the needs and risks behind it. It tries the change as a user would. It also looks for what is missing, and for what nobody asked for.

Then check each finding yourself, and try to prove it wrong. Keep those that you can show, with a command and its output or the text it goes against. Leave out what the project's checks say already.

For each, say what goes wrong for whom, and what is at fault: the change, the design, what should hold, or something taken for granted. Mark what has to be fixed. Give at most three pieces of advice beside that.

In a later round, first say of each earlier finding whether it is fixed, then look at what changed since.

Change nothing on the branch. End with the `handoff` skill: the verdict first. The next stage is the earliest one at fault, or a person when nothing has to be fixed. "Nothing found" is a good result: say what you tried.
