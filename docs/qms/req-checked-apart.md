---
status: draft
because: risk-looks-done
---

# The project's own checks say whether it is done

Factory shall take a change as done only when the project's own (deterministic) checks pass on a clean copy of it, whatever the agent says.

## Background

The project's CI can be that clean copy. The agent needs to run the checks while it works too, also those that start containers: a check that it cannot run is skipped or faked.
