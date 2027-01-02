---
name: handoff
description: Compact the current conversation into a handoff document for a person or a fresh agent. Use at the end of a stage, or when stopping halfway.
---

# Handoff

Write for someone who knows the ticket and the repository, and nothing of this conversation. Leave it as a comment on the ticket or as your final answer.

- Say first what the person has to know or decide. Give open questions a number and your advice, so that "yes" is an answer.
- Then what the next one cannot find elsewhere: why, what was tried and did not work, what was not checked.
- The next one may read only this handoff: take along what still counts of earlier ones.
- Point to commits, documents and tickets instead of repeating them.
- Leave out what is obvious, and every secret and private detail.

Open with frontmatter:

```yaml
---
next: build
person: sign the three documents # if they have to do something first
stage: design # the one that ends here
commits: 4f2a91c..9b1e0d2 # what it added, if anything
---
```

- `next` is always there. With a question, it is the stage that needs the answer.
- `person` is what someone has to decide or sign first. Leave it out when work can go on without them.

| Next | When |
| --- | --- |
| `explore` | something has to be found out first |
| `define` | what should hold is missing or wrong |
| `design` | how it is done is missing or wrong |
| `build` | it is clear what to make or repair |
| `review` | a change is made, and its checks pass |
| `merge` | a review found nothing that has to be fixed |

Push what you committed to the ticket's branch. When you cannot push, leave it there. Never mark the ticket as ready: that is the person's responsibility.
