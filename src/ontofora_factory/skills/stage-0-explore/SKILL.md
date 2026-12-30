---
name: stage-0-explore
description: Find out what is not known yet, so that the next stage can decide or build.
argument-hint: "A ticket, or what it is about"
disable-model-invocation: true
license: MIT
---

# Explore

Read the ticket, its last handoff and what people wrote after that. Look up earlier comments, links and the branches `<number>-*` when you need them.

Name the questions that stand in the way, sharply enough that you would recognise an answer. Drop those whose answer would change nothing. Then take the way that fits each:

- **How something out there works:** the `research` skill.
- **Whether an idea holds, or how it should feel:** the `prototype` skill.
- **Why something breaks:** the `diagnosing-bugs` skill, up to the cause.
- **How it works here:** read the code and run commands.

Doubt what the ticket takes for granted too: a wrong premise is the best thing to find here.

What you make is there to learn from, and is never merged. Commit it on a branch of its own, `<number>-explore-<words>`, from the ticket's branch.

When too much is open for one session, use the `to-tickets` skill to propose a ticket for each question that you can state.

End with the `handoff` skill. Give for each question the answer, what shows it, and how sure you are. Say which choices are left to a person, with your advice.
