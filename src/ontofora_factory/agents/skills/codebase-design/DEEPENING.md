# Deepening

How to turn a cluster of shallow modules into a deep one. Uses the vocabulary in [SKILL.md](SKILL.md).

## Find the candidate

Deepening pays where change happens. Unless you were told where to look, start from the history: the files that change most, and those that change together. There, look for:

- a concept that takes many small modules to understand;
- pure functions extracted for a test, while the bugs are in how they are called;
- modules that know the same thing;
- code that is hard to test through its interface.

Apply the deletion test. You have a candidate when you can say in one line what the deep module would hide, and what its callers would no longer have to know.

## Sort its dependencies

The kind of dependency decides how the module is tested, and whether it needs a port: an interface at the seam, with the adapter passed in.

| Dependency | Port | In tests |
| --- | --- | --- |
| **In-process**: computation, state in memory | none: merge | directly |
| **Local stand-in**: a database or file system that has one | none: the seam stays internal | with the stand-in running (PGLite for Postgres, a temporary directory) |
| **Remote but yours**: another service of your own | yes: the logic stays in the deep module, the transport is an adapter | with an adapter in memory |
| **Remote and not yours**: Stripe, Twilio | yes, with only the operations you use, in the domain's words | with a fake that behaves as the documentation or a recorded response says |

## Replace, don't layer

1. Write tests at the interface of the deep module, for the behaviour that callers rely on now.
2. Move the implementation behind it, then every caller, with fixtures, configuration and documents.
3. Delete the old modules, and the tests that only tested them.

Done when a search for the old names finds nothing, and a refactor inside the module breaks no test.
