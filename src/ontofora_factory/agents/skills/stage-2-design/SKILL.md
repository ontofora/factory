---
name: stage-2-design
description: Decide how to do it and in which parts, up to the interfaces.
argument-hint: "A ticket, or what it is about"
disable-model-invocation: true
license: MIT
---

# Design

Read the ticket, its last handoff and what people wrote after that. Look up earlier comments, links and the branches `<number>-*` when you need them.

What should hold was agreed. When that turns out wrong or incomplete, say so and stop, instead of designing around it. When the ticket holds only questions, stop before you research them: the next stage is `explore`.

1. Read the code that this touches, and what was decided about it.
2. Use the `codebase-design` skill for the shape: which modules, which interfaces, where the seams for tests are. For an interface that matters, design it twice.
3. Use the `grilling` skill on the choices that are a person's: hard to undo, or a matter of taste. Settle the others yourself. A question that only running code answers is for the `prototype` skill.
4. Write down the decisions that the `domain-modeling` skill finds worth it, and the specifications that others rely on, in the project's own form. Interfaces can go in the code: files, signatures and comments, without behaviour. When the project's checks refuse that, or the design is small, the handoff is enough.
5. When it is more than a person can judge in one sitting, use the `to-tickets` skill.
6. Let an agent with a fresh context try to build it in its head: where would it have to guess?

Leave the builder free in all that does not matter. All documents that you wrote or changed are drafts: a person signs them.

End with the `handoff` skill. Say first what the person decides by signing, and what is hard to undo.
