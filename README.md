# ontofora-factory

[![ci](https://github.com/ontofora/factory/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ontofora/factory/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/ontofora-factory)](https://pypi.org/project/ontofora-factory/)

Lets agents take work from a ticket to a pull request, within bounds a person sets.

Each session starts with only the context, skills and rights that its work needs. A person decides what is worked on and what is merged, and can see at any time where the work stands.

## Use

Factory runs on Linux with `/dev/kvm`, and needs `git`, a logged-in [`gh`](https://cli.github.com) and [Claude Code](https://claude.com/claude-code). It is not on PyPI yet:

```sh
uv tool install git+https://github.com/ontofora/factory
```

In a clone of a repository on GitHub, write what you want in `.local/tickets/5-late-fee/ticket.md` ([the format](docs/qms/spec-local-tickets.md)). Then:

```sh
factory start 5 --stage build
```

An agent works on it in a new small VM: it can reach the places that packages come from, and has none of your keys. It has the repository's `just setup` and `just ci` to work with, and factory runs `just ci` once more on a clean copy. What you get is a draft pull request, and a handoff on the ticket that says whose turn it is.

Factory uses Claude Code's own login, and stops a session at 100 requests or 60 minutes. Another model or budget goes in `~/.config/factory/config.toml` ([the settings](docs/qms/spec-settings.md)).

So far, factory does the stages `design` and `build`, one ticket at a time. [What it is to become](docs/qms/req-overview.md) says the rest.

## Work on it

With [mise](https://mise.jdx.dev/getting-started.html) activated in your shell:

```sh
mise trust && mise install
just setup
just ci
```

To release, run `just release`: it says what comes next. Before the first release, read the comments in `.github/workflows/release.yml`: a registry may have to trust this repository.
