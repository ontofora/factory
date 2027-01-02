---
status: draft
because: [req-ticket-is-enough, req-review-both-ways]
---

# What people and agents leave, and find

Whoever works on a ticket, a person, factory or another agent, leaves and finds the same things in the same places. Together they are its **thread**:

| What | Where |
| --- | --- |
| what is wanted | the body of the ticket |
| handoffs (`spec-handoff`), questions and answers | comments on the ticket |
| what was agreed, and the change | the ticket's branch, `<number>-<words>`, and its pull request |
| a remark about one place | the pull request, or a `NOTE:` in the file |
| notes, attempts and prototypes of `explore` | a branch `<number>-explore-<words>`, never merged |

What has to outlast the ticket goes into documents or code before it closes. Nobody has to read a closed ticket.

**The branch** gets one commit from a session, or more when each can be judged by itself, and none before it is rewritten:

- Factory brings the branch up to date with the one that it merges into before a session, which undoes no sign-off, and pushes it after. On a conflict it does not start.
- Factory opens the pull request, as a draft, once there is something to judge: a design too. When a review leaves nothing to fix, it takes the draft mark off.

**A session** is told its stage and the ticket. It reads the ticket, the last handoff and what people wrote after that, which guides any stage. The rest it looks up when it needs it.

Its workspace has no login for GitHub. So factory puts in a clone with all branches of the ticket, and its thread, parent and blockers as files:

```text
.local/tickets/7-late-fee/ticket.md
.local/tickets/7-late-fee/comments/1.md
```

Tickets can also live in that form, in one clone on the host, where factory makes sure that git ignores them. The words in the name are letters, digits and hyphens, as the branch gets the same name. `ticket.md` opens with fields named as GitHub's:

```yaml
title: Charge no late fee on holidays
state: open # or closed
type: feature # or bug, chore
labels: [factory:ready, "factory:stage:build"]
parent: 3
blocked_by: [5, "owner/other#2"] # a number alone is of the same repository
```

- To answer a handoff, write the next file in `comments/`.
- A comment of an agent opens with `author` and `created`, and one about a line of the change with `path` and `line` too.
- A workspace gets a copy, of which only `pull-request.md` comes back: the text of the pull request, which the lead writes beside `ticket.md`. The next session finds it there as people left it on GitHub.
- Who can write in the folder is trusted: a file does not show who set a label.

## Background

Comments of people who may not write to the repository could give orders. With GitHub issues, factory leaves them out, and says that there are some.

Beside the thread, factory keeps a private record of each session (`req-sessions-kept`), which no session gets.
