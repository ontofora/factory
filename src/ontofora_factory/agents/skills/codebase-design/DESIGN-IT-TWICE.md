# Design It Twice

The first design is unlikely to be the best (Ousterhout). For an interface that is hard to undo, compare designs that differ **radically**. Uses the vocabulary in [SKILL.md](SKILL.md).

## 1. Frame the problem

Write down:

- what any design has to satisfy, and what is already decided;
- the calls that it has to serve: real ones from the code, or from the ticket;
- the dependencies, and their kind (see [DEEPENING.md](DEEPENING.md)).

When a person is there, show them this and go on. They can correct it while you work.

## 2. Make the designs

Make at least three, each under another constraint:

- **Smallest interface**: one to three entry points, with the most behaviour behind each.
- **Most common caller**: the default case is trivial, and the rare one is possible.
- **Another cut**: divide the work by other knowledge than the first idea does, or let an existing module take it on.
- **Ports and adapters**, when dependencies are remote.

Let a sub-agent with a fresh context make each one, in parallel, so that they do not grow alike. Give each the frame, its constraint, the files to read, the vocabulary and the project's glossary, but not the other designs. Without sub-agents, finish one before you start the next.

Each design gives:

1. The interface: types and functions, with invariants, order and errors
2. The calls from the frame, written out against it
3. What it hides
4. Its dependencies and adapters
5. Where it is weak

## 3. Choose

Compare them, and what is there now, by what callers have to write and know. Then by **depth**, **locality** (try the next likely change on each) and where the **seam** is.

Recommend one, and say why. Take over what is better in another design only where it fits: a mix of all is usually worse than each.
