---
status: draft
because: [req-ticket-is-enough, req-overview]
---

# Tickets as files

A ticket as a folder in `.local/tickets/` of its repository, which git ignores:

```text
.local/tickets/7-late-fee/ticket.md
.local/tickets/7-late-fee/comments/1.md
```

The number identifies it, the words are for people. `ticket.md` opens with:

```yaml
title: Charge no late fee on holidays
state: open # or closed
type: feature # or bug, chore
labels: [factory:ready, "factory:stage:build"]
parent: 3
blocked_by: [5, "owner/other#2"]
```

- The fields have the names and meaning of GitHub's, so that a ticket can move there.
- A comment opens with `author` and `created`.
- They are in one clone, on the host. Factory gives a session the text, as its workspace does not have the file.
- Who can write in the folder is trusted: a file does not show who set a label.
- When its pull request is merged, factory closes the ticket, as GitHub does by itself.

In links, `parent` and `blocked_by` take `5` for a ticket of the same repository, and `owner/name#5` for one of another.

## Background

This is one of the places where tickets can be kept, all behind the same interface. GitHub issues are the other to start with (`dec-work-in-tickets`).
