---
status: draft
because: [req-session-ends-clearly, req-rights-enforced]
---

# The stages

| Stage | Leaves | May change | Web | Judged by |
| --- | --- | --- | --- | --- |
| `explore` | findings, perhaps a prototype | anything, on a branch that is never merged | yes | a person |
| `define` | needs, risks, requirements | those documents, and the glossary | no | a person |
| `design` | decisions, specifications, cases | those documents, and the glossary | yes | a person |
| `build` | a change that passes the checks | all but `docs/qms/` | no | the checks |
| `review` | findings | nothing: it runs commands in a copy that is thrown away | no | a person |
| `release` | a version in use | the version, the changelog and the lock files | no | a person |

- A session can pass through several stages, and stops where a person has to judge.
- No stage makes a document active.
- A change to the checks themselves is always pointed out.

## Background

A first guess, to be tried on real tickets: six may be too many.

NOTE: after DevOps cycle and mattpocock's and Warp's conventions

NOTE: potentially different stages depending on type of ticket

NOTE: where is ticket split (when needed)?

NOTE: could, in test-driven-dev build be split? Or is that just a skill? We're trusting here that build agents will write good tests, not cheat and not alter e.g., configs of checks

NOTE: good direction but to be iterated on
