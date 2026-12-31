# Conventions

How we design, name and write, where no check can enforce it. A review holds each change against it.

The rules come from looking back on finished work. One that a check can enforce becomes a check instead.

## Design

The `codebase-design` skill has the rules, after John Ousterhout's *A Philosophy of Software Design*.

## Names and comments

- A name should give a reader who sees it in isolation the right picture. When a good name is hard to find, revisit the design.
- One thing has one name: the glossary's, if it is there.
- A comment says what the code cannot: why, a unit, a limit, what a caller may count on. When it has to explain what the code does, make the code plainer.

## Writing

- A fact stands in one place, next to what it is about or likely to be looked at; elsewhere, link to it.
- Say what is, not what was: git remembers.
- Leave out what is obvious or the default, until someone got it wrong because it was not said.

## This project

Rules that hold only here. The sections above come from the template, which updates them.
