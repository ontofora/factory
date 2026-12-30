---
name: stage-1-define
description: Agree on what should hold and why, before anyone decides how.
argument-hint: "A ticket, or what it is about"
disable-model-invocation: true
license: MIT
metadata:
  note: "coupling with `qms` is present here, to be refined"
---

# Define

Read the ticket, its last handoff and what people wrote after that. Look up earlier comments, links and the branches `<number>-*` when you need them.

Settle what should be true for whom, why, and what could go wrong. How it is done comes later: when a solution comes up, ask what it is for.

1. Look for what was agreed already. New work often changes an agreement instead of adding one.
2. Use the `grilling` skill on what is open, and the `domain-modeling` skill for the words and process.
3. Write what was settled as needs, risks, requirements and test cases, in the project's own form. Each is one thing that can be shown to hold or not. Be hygienic and clear: avoid overstating the obvious, being redundant or introducing inconsistencies, and each document should be understandable for an outside contributor or auditor.
4. Let an agent with a fresh context read the drafts beside the ticket: what is missing, what contradicts, what is really a solution?

Change only those documents and the glossary. All that you wrote or changed is a draft: a person signs it.

End with the `handoff` skill. Say first what the person agrees to by signing, and what that rules out.
