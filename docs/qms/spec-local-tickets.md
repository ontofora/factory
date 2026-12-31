---
status: draft
because: [req-ticket-is-enough, req-overview]
---

# Tickets as files

A ticket as a folder in `.local/tickets/` of its repository. Factory makes sure that git ignores it there, in `.git/info/exclude`:

```text
.local/tickets/7-late-fee/ticket.md
.local/tickets/7-late-fee/comments/1.md
```

The number identifies it. The words are for people, in letters, digits and hyphens, as the branch gets the same name. `ticket.md` opens with:

```yaml
title: Charge no late fee on holidays
state: open # or closed
type: feature # or bug, chore
labels: [factory:ready, "factory:stage:build"]
parent: 3
blocked_by: [5, "owner/other#2"]
```

- The fields have the names and meaning of GitHub's, so that a ticket can move there.
- To answer a handoff, write the next file in `comments/`.
- A comment of an agent opens with `author` and `created`, and one about a line of the change with `path` and `line` too. A handoff has its own fields beside them (`spec-handoff`).
- They are in one clone, on the host. A workspace gets a copy, of which nothing comes back but the text of the pull request, `pull-request.md`, which the lead writes beside `ticket.md`. It is kept in the pull request only: the next session finds it in the same place, as people left it there.
- Who can write in the folder is trusted: a file does not show who set a label.

In links, `parent` and `blocked_by` take `5` for a ticket of the same repository, and `owner/name#5` for one of another.

## Background

This is the first of the places where tickets can be kept, all behind the same interface. GitHub issues follow (`dec-work-in-tickets`).
