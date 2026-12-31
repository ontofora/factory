---
status: draft
because: [req-session-ends-clearly, req-rights-enforced, req-person-signs-off]
---

# The stages

| Stage | Answers | Leaves | May change | Web | Then |
| --- | --- | --- | --- | --- | --- |
| `explore` | what is not known yet? | findings: an answer, a cause, a failing test, a prototype | anything, on a branch that is never merged | yes | what it proposes, but not past a draft that nobody signed |
| `define` | what should hold, and why? | needs, risks, requirements | those documents, and the glossary | no | a person signs off |
| `design` | how, and in which parts? | decisions, specifications, cases, and interfaces in code | those documents, the glossary, and code without behaviour: files, signatures, comments | yes | a person signs off |
| `build` | does it work? | a change, with its tests | all but `docs/qms/` and the glossary | no | `review` |
| `review` | is it right, and the right thing? | findings | nothing: commands run in a copy that is thrown away | no | the earliest stage at fault, or a person when nothing is left to fix |

Each can also end in questions, a proposal to split, or why it failed, and always leaves a handoff (`spec-handoff`). A ticket skips the stages that it does not need.

Before anything follows, factory judges what a session leaves (`spec-session-judged`).

From any stage, work can go (back) to `explore`, when something has to be found out, on the web or by an experiment.

So work goes back by itself, but never on from `define` or `design` without a person. It is their turn as well after questions, a proposal to split or a failure, and when work would go back a third time since their last turn.

What a person does then:

- They answer, change or comment, on the ticket or in the pull request, and start it again. With that they agree to what is on the ticket and its branch.
- They choose the stage: `design` for a fault in the design. Without a choice it is the `next` of the last handoff. Whichever it is, what they wrote guides it (`spec-thread`).
- `build` can work from draft documents. The person makes them `active` on the branch before merging it. That alone needs no new review.

For every stage holds:

- **Web** means a worker that searches and reads it for the lead. Commands reach only what tools and packages are installed from, which includes `github.com`, without a login.
- A document that it wrote or altered is a draft, also when it was active before.
- Only a person changes `.github/workflows/`: GitHub runs it unseen.
- It leaves alone the settings of checks and the instructions for agents, unless the ticket names them. Factory lists such changes for the person.

## Background

When `review` finds a fault in the design, `design` drafts a way out, so that the person judges more than a complaint.

Releasing and running a product become stages when we need them; all of DevOps is the long-term target.

NOTE: this document is in a good direction but to be iterated on; clarity, simplicity, validated
