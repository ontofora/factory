---
status: active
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
type: feature # or bug, chore, question
labels: [factory:ready, "factory:stage:build"]
parent: 3
blocked_by: [5, "owner/other#2"]
```

- The fields have the names and meaning of GitHub's, so that a ticket can move there.
- A comment opens with `author` and `created`. When a ticket waits for a person, factory's last comment says for what.
- They are in one clone, on the machine where factory runs. Factory gives a session the text, as its workspace does not have the file.
- Whether it is blocked follows from `blocked_by`, and is written nowhere in the content.

These labels are factory's:

| Label | Says |
| --- | --- |
| none of these | nobody agreed to start yet |
| `factory:ready` | a person agreed that a session starts |
| `factory:running` | a session is working on it |
| `factory:waiting` | a person has to judge or answer |
| `factory:stage:<name>` | the stage it is in, or starts at |

In links, `parent` and `blocked_by` take `5` for a ticket of the same repository, and `owner/name#5` for one of another.

## Background

This is one of the places where tickets can be kept, all behind the same interface. GitHub issues are the other to start with (`dec-work-in-tickets`).
