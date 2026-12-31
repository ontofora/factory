# Factory's skills

One for each stage, and the ways of working that they use. `npx skills add ontofora/factory --no-lockfile` copies them into a project.

Unlike the rest of factory, they are under the [MIT License](LICENSE), so that any project can take them.

| From [Matt Pocock's](https://github.com/mattpocock/skills) at `558baad` | |
| --- | --- |
| as they were, but for formatting, and how they name the glossary and each other | `diagnosing-bugs`, `pr`, `prototype`, `writing-for-agents` |
| changed | `codebase-design` (rules from Ousterhout and *The Pragmatic Programmer*, with the smells of his `code-review` as signs, and what agents get wrong), `domain-modeling` (a project's own places), `grilling` (when nobody is there), `handoff` (on the ticket), `research` (on the ticket's branch), `retro` (many sessions), `tdd` (refactors, asks nobody), `to-tickets` (our headings) |

The `stage-` skills are ours. They took steps from his `to-spec`, `implement` and `code-review`.

## Keeping `codebase-design` sharp

One entry is one principle, in one place: what good looks like, then the *signs* that it is missing.

- **Add** one when agents got it wrong twice, or did great harm once, and no check can catch it. First see whether a sign on an entry that is there will do.
- **Delete** one when agents do it without being told.
- What holds in one project goes in its `docs/conventions.md`.

"When you build" goes against habits that were measured in 2026. Try it again with each new model:

| Habit | Seen in |
| --- | --- |
| Adds beside duplicated code, unless told that the design is its own: it merged the copies in under 10% of runs, and in about 75% when told. It then also changed what nobody asked for | [Anthropic, on Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2) |
| Writes anew what exists | [More Code, Less Reuse](https://arxiv.org/abs/2601.21276) |
| Puts ever more into functions that are complex already. Guidance makes the start better, not the decline | [SlopCodeBench](https://arxiv.org/abs/2603.24755) |
| Adds what nobody asked for: tests, wider scope, guards | [Don't Over-Engineer It](https://arxiv.org/abs/2612.04613) |
| Cleans up little in one pass at the end, more when it does so along the way | [Evaluating Code Slop](https://arxiv.org/abs/2612.01914) |
