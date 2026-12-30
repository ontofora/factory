---
status: draft
because: [req-ticket-is-enough, req-review-both-ways]
---

# What people and agents leave, and find

Whoever works on a ticket, a person, factory or another agent, leaves and finds the same things in the same places. Together they are its **thread**:

| What | Where | Lasts as long as |
| --- | --- | --- |
| what was agreed, and the change | the ticket's branch, then the main branch | the product |
| what is wanted | the body of the ticket | the ticket |
| handoffs, questions and answers | comments on the ticket | the ticket |
| a remark about one place | the pull request, or a `NOTE:` in the file | it is resolved |
| notes, attempts, prototypes of `explore` | a branch `<number>-explore-<words>`, never merged | the ticket |

How a session finds them:

- It is told its stage, what that may change, and which ticket. It reads the ticket, the last handoff and what people wrote after that. The rest it looks up when it needs it.
- So a handoff stands alone: it takes along what still counts of those before it.
- What a person wrote guides any stage: what to look at, what to weigh, what to change.
- What has to outlast the ticket goes into documents or code before it closes. Nobody has to read a closed ticket.

In factory, a workspace has no way to reach GitHub. So factory puts the thread in it, in the form of `spec-local-tickets` wherever the ticket is kept, with the ticket's parent and what blocks it, and a clone with all branches of the ticket. An agent then looks as it would in a person's clone.

Comments of people who may not write to the repository could give orders. Factory leaves them out, and says that there are some.

## Background

Beside the thread, factory keeps a private record of each session (`req-sessions-kept`). It is for looking back, and no session gets it.
