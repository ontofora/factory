# ontofora-factory

[![ci](https://github.com/ontofora/factory/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ontofora/factory/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/ontofora-factory)](https://pypi.org/project/ontofora-factory/)

Lets agents take work from an issue to a pull request, within bounds a person sets.

Each role, such as one that researches or one that writes, starts with only the context, skills and permissions its work needs. A person decides what is worked on and what is merged, and can see at any time where the work stands.

## Use

```sh
uv add ontofora-factory
```

```python
from ontofora_factory import greet

greet("Ada")  # "Hello, Ada."
```

## Work on it

With [mise](https://mise.jdx.dev/getting-started.html) activated in your shell:

```sh
mise trust && mise install
just setup
just ci
```

To release, run `just release`: it says what comes next. Before the first release, read the comments in `.github/workflows/release.yml`: a registry may have to trust this repository.
