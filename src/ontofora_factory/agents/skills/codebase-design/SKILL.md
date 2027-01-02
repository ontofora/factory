---
name: codebase-design
description: Design deep modules, and keep a codebase easy to change. Use when thinking through a design, improving an interface, placing a seam, making code testable, building or refactoring, or judging the design of a change, or when another skill needs the deep-module vocabulary.
---

# Codebase Design

Design **deep modules**: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface. The aim is a codebase that is **easy to change**: of two designs that both work, take the one that makes the next change easier.

What the project has decided goes first. When a decision forces a worse design, raise the decision, with what it costs, instead of quietly working around it.

## Vocabulary

Use these terms exactly, in names, documents and findings.

- **Module**: anything with an interface and an implementation, at any scale: a function, class, package, or a slice through several tiers. *Not*: component, service, unit.
- **Interface**: everything a caller must know to use the module: types, but also invariants, order of calls, errors, configuration and performance. *Not*: API, signature.
- **Implementation**: what is inside a module.
- **Depth**: how much behaviour a caller or a test gets for each thing it has to learn. **Deep**: much behaviour behind a small interface. **Shallow**: the interface is nearly as complex as what it hides. Lines of code do not count.
- **Seam** (Michael Feathers): where behaviour can change without an edit in that place; where a module's interface lives. *Not*: boundary, which is DDD's.
- **Adapter**: what satisfies an interface at a seam. It names the role, not what is inside.
- **Leverage**: what callers get from depth: one implementation serves many call sites and tests.
- **Locality**: what maintainers get from depth: a change, a bug and the knowledge about it stay in one place.

## When you design

1. Collect what the design has to serve: the calls that will be made, and the decisions that are likely to change.
2. Give each of those decisions a module, new or existing. Say in one line for each module what it hides. When you cannot, cut differently.
3. Write the calling code, then the interfaces that it asks for.
4. Try the next likely change on it, and count the modules that it touches.

Think in modules and interfaces here, and leave the inside to the builder. Spend effort by what a mistake costs: stored formats, published interfaces and what many callers use are hard to undo, so [design those twice](DESIGN-IT-TWICE.md). Elsewhere, take the simple design and go on.

[DEEPENING.md](DEEPENING.md) is for code that exists: which shallow modules to merge, how, and how each kind of dependency is tested.

## When you build

Shape the code that your change touches as its long-term maintainer would. Look back after each piece of work: one cleanup at the end finds little.

- **Find what exists.** Before you write a helper, a type or a client, search for what it *does*, under other names too, and in the libraries at hand. Extend that one. *Signs:* two ways to do one thing.
- **Make room, then add.** Reshape the code until the change fits, in a commit of its own that keeps behaviour and tests as they are. *Signs:* a copy with tweaks, a flag between old and new, one more branch in the function that is already the hardest to read, Shotgun Surgery.
- **Replace, don't layer.** Move every caller, then delete the old path. Keep compatibility for what you cannot edit: published interfaces and stored data. *Signs:* a shim for callers in the same repository.
- **Go through the callers.** When what a function accepts, returns or raises changes, each caller was written against the old contract. *Signs:* a tidy that changes what a test expects.
- **Every part has a user.** Each parameter, option, layer and fallback serves a caller or a requirement that you can point to. *Signs:* Speculative Generality, a guard for what cannot happen.
- **Stay with the change.** Report what else you would improve, and leave it as it is.

The result looks as if the system had been designed with this change in mind.

## When you review

Hold the work against the principles and "When you build". [REVIEW.md](REVIEW.md) says what makes a finding real.

## Principles

Each says what good looks like, then the signs that it is missing.

### Modules

- **Every module earns its interface.** Imagine it gone: its complexity comes back in every caller. *Signs:* the complexity would go too, a Middle Man, a wrapper around a wrapper, a parameter passed through layers that ignore it.
- **The common case is one call.** The module picks defaults, and does what all its callers would otherwise do. The rare case has its own entry. *Signs:* callers that repeat the same steps, an option whose best value the module could work out, a boolean that picks between two behaviours.
- **Somewhat general.** The functionality covers today's needs; the interface is not tied to one of them. `delete(range)` serves what `backspace()` and `delete_selection()` do. What is special to one caller stays in that caller. *Signs:* a shared function that checks who calls it, one method for each screen or story.
- **What is understood together stays together.** Split where it makes both parts simpler to use, whatever the length. *Signs:* Conjoined Methods, where one cannot be read without the other; Divergent Change, where one module changes for unrelated reasons.
- **Easy to describe.** Its contract is short, and complete without the inside. *Signs:* no honest name comes, a comment that has to explain how it works.

### Knowledge

- **Each decision is known to one module.** This is about knowledge, not text: blocks that look alike but change for different reasons stay apart. *Signs:* a format, key, unit or rule in several modules; Repeated Switches.
- **Cut by knowledge.** What knows the same thing is one module, at whatever moment it runs. *Signs:* Temporal Decomposition: read, parse and write apart, and all of them know the format.
- **The owner of the data decides.** Callers ask for the result: `order.shipping_fee()`. *Signs:* Feature Envy, Message Chains, internals handed out.
- **Types say what is valid.** A type for each concept that can be confused, and one for each state. *Signs:* Primitive Obsession, Data Clumps, a dictionary with known keys, optional fields of which only some combinations make sense.
- **Coupling is visible.** What two modules share is in a type, a call or a single owner. *Signs:* a required order of calls, a string key that must match elsewhere, state that several change.

### Errors

- **The normal case covers it.** Choose a contract in which the case is no error: removing what is not there succeeds, an empty list instead of none. *Signs:* special cases that every caller has to know.
- **Checked once, at the edge.** Validate where untrusted data enters, turn it into a type that cannot be wrong, and trust it from there on. *Signs:* the same check in each layer.
- **Failure is visible.** An error is handled where something can be done about it, low down or once at the top; a bug stops the work. A fallback is behaviour that somebody asked for. *Signs:* a broad catch that logs and goes on, a default in place of an error, each layer wrapping it again.
- **All or nothing.** Compute first and commit last; who opens it closes it. *Signs:* a failure halfway that leaves changed state.

### Seams and tests

- **A seam has two adapters.** Something really varies there. A fake for tests counts as the second when the real thing cannot run in a test. *Signs:* an interface with one implementation.
- **A seam speaks the domain's language.** Any adapter fits it. *Signs:* the shape of one library, a caller that asks which adapter it got.
- **The interface is the test surface.** Tests use what callers use, and survive a refactor. *Signs:* private access, mocks of the project's own modules, code that exists only for a test.
- **Deciding is apart from doing.** Code that decides takes values and returns values; a thin layer around it does the I/O. The clock, randomness and clients come in as arguments. *Signs:* a rule that cannot be tested without a network.

### Reading

- **A name gives the right picture on its own.** One word for one thing: the glossary's, if it is there. A boolean reads as a statement: `is_visible`. *Signs:* Mysterious Name: `data`, `manager`, `process`.
- **Code does what a reader expects.** What was learned in one place holds in the next. *Signs:* a getter that writes, a constructor that starts work, a second style beside the first.
- **A comment says what the code cannot**: why, a unit, a limit, what a caller may count on. *Signs:* it repeats the code, or tells its history.

When two principles pull in opposite directions, the abstraction or the seam is probably in the wrong place: move it instead of picking a side.
