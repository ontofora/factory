---
status: draft
because: [req-session-ends-clearly, req-rights-enforced, req-person-signs-off]
---

# The stages

| Stage | Answers | Leaves | May change | Web |
| --- | --- | --- | --- | --- |
| `explore` | what is not known yet? | findings: an answer, a cause, a failing test, a prototype | anything, on a branch that is never merged | yes |
| `define` | what should hold, and why? | needs, risks, requirements | those documents, and the glossary | no |
| `design` | how, and in which parts? | decisions, specifications, cases, and interfaces in code | those documents, the glossary, and code without behaviour: files, signatures, comments | yes |
| `build` | does it work? | a change, with its tests | all but `docs/qms/` and the glossary | no |
| `review` | is it right, and the right thing? | findings | nothing: commands run in a copy that is thrown away | no |

Each can also end in questions, a proposal to split, or why it failed, and always leaves a handoff (`spec-handoff`). A ticket skips the stages that it does not need.

| After | Comes |
| --- | --- |
| `explore` | the stage that it proposes |
| `define`, `design` | a person, who signs off |
| `build` | `review` when the change passes the project's checks and the rights of the stage, else `build` |
| `review` | the earliest stage at fault, or a person when nothing is left to fix |

So work goes back by itself, but never past `define` or `design` without a person. It is their turn as well after questions, a proposal to split or a failure, and instead of a third `build` in a row, or when work would go back a third time since their last turn.

What a person does then:

- They change or answer what they like, and set `factory:ready` again. With that they agree to what is on the ticket and its branch.
- They can choose another stage. Factory set the label to the one proposed.
- `build` can work from draft documents. The person makes them `active` on the branch before merging it. A commit that does only that needs no new review.

For every stage holds:

- A document that it wrote or altered is a draft, also when it was active before.
- It leaves alone the settings of checks and the instructions for agents, unless the ticket names them.

## Background

After `review` finds a fault in the design, `design` prepares a new draft, so that the person judges a way out and not only a complaint.

Releasing and running a product become stages when we need them; the entire DevOps cycle is the long-term target.

NOTE: this document is in a good direction but to be iterated on; clarity, simplicity, validated
