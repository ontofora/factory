---
name: handoff
description: Hand work over to a person or a fresh agent, as a comment on its ticket. Use at the end of a stage, or when stopping halfway.
---

# Handoff

Write for someone who knows the ticket and the repository, and nothing of this conversation. Leave it as a comment on the ticket, or on its pull request once there is one. When you cannot comment, give it as your answer.

- Say first what the person has to know or decide. Give open questions a number and your advice, so that "yes" is an answer.
- Then what the next one cannot find elsewhere: why, what was tried and did not work, what was not checked.
- Point to commits, documents and tickets instead of repeating them.
- Leave out what is obvious, and every secret and private detail.

Close with a block for programs:

```yaml
stage: build
commit: 4f2a91c # the last one on the branch
next: review # explore, define, design, build, review or person
```

Push your commits to the ticket's branch. Do not mark the ticket as ready: that is how a person agrees.
