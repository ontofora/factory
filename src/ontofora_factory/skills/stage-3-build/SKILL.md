---
name: stage-3-build
description: Build what a ticket asks for, with its tests, on its branch.
argument-hint: "A ticket, or what it is about"
disable-model-invocation: true
license: MIT
---

# Build

Read the ticket, its last handoff and what people wrote after that. Look up earlier comments, links and the branches `<number>-*` when you need them.

1. **New behaviour:** use the `tdd` skill, at the interfaces that the design names. **A bug:** use the `diagnosing-bugs` skill until one command fails because of it.
2. When the code makes the change hard, first make the change easy, in a commit of its own.
3. Run the project's checks as you go, and all of them at the end.
4. Read the whole diff once as its reviewer would, with the `codebase-design` skill in mind. Take out what nobody asked for.

Aim for what the ticket wants, not only for its letters. When an agreement, a check or a test stands in the way of a good result, do not bend it, and do not build something worse to fit it: say so in the handoff, with what you would change. Stop only when the work depends on it.

After a review, answer each finding: fixed, or why not.

Leave commits on the ticket's branch, one unless parts can be judged apart. Push it, write the pull request with the `pr` skill, and end with the `handoff` skill: what is not done, what you doubt, and what you tried that did not work.
