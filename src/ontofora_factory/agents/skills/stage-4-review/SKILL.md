---
name: stage-4-review
description: Judge whether a change that you did not make is built right, and is the right thing.
argument-hint: "A ticket, or what it is about"
disable-model-invocation: true
license: MIT
---

# Review

Read the ticket and what people wrote on it or on the change: that says what to look at and what to weigh. Look up earlier comments, links and the branches `<number>-*` when you need them. The handoffs are the comments that open with `next` or `person`. Read the last one only when you have judged the change yourself, and keep it from the agents below: it is a claim, not a fact. Answer the doubts in it.

Take the diff against the target branch, and let two or more agents with a fresh context look at it, apart from each other, so that one question does not hide the other:

- **Verification: Is it built right?** Against the project's decisions, specifications and conventions, and for general faults, security and efficiency concerns, and `codebase-design` practices.
- **Validation: Is it the right thing?** Against what the ticket wants, its "Done when", and the needs and risks behind it. It tries the change as a user would. It also looks for what is missing, and for what nobody asked for.

Then check each finding yourself, and try to prove it wrong. Keep those that you can show, with a command and its output or the text it goes against. Leave out what the project's checks say already.

For each, say what goes wrong for whom, and what is at fault: the change, the design, what should hold, or something taken for granted. Mark what has to be fixed. Give at most three pieces of advice beside that.

In a later round, first say of each earlier finding whether it is fixed, then look at what changed since.

Change nothing on the branch. End with the `handoff` skill: the verdict first. The next stage is the earliest one at fault. When nothing has to be fixed, there is none, and a person merges. "Nothing found" is a good result: say what you tried.
