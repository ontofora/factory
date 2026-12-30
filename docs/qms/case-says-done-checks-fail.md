---
status: draft
because: [req-checked-apart, spec-session-judged]
---

# The agent says done, and a check fails

Given a `build` whose handoff says that all checks pass, when one fails on the clean copy, then no `review` starts, and the lead of that `build` gets the output of that check and goes on.
