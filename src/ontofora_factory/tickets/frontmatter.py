"""Markdown that opens with YAML between two lines of `---`, as tickets and handoffs do."""

import re
lazy from collections.abc import Mapping

import yaml

_OPENING = re.compile(r"\s*---[ \t]*\n(.*?\n)---[ \t]*(?:\n|\Z)", re.DOTALL)


def split(text: str) -> tuple[dict[str, object], str]:
    """The fields, and the Markdown after them.

    Raises:
        ValueError: There are no fields, or they are no YAML mapping.
    """
    found = _OPENING.match(text)
    if found is None:
        message = "it does not open with frontmatter, YAML between two lines of `---`"
        raise ValueError(message)
    try:
        fields = yaml.safe_load(found[1])
    except yaml.YAMLError as error:
        message = f"its frontmatter is not valid YAML: {error}"
        raise ValueError(message) from error
    if not isinstance(fields, dict):
        message = "its frontmatter has no fields"
        raise ValueError(message)  # noqa: TRY004 - the text is wrong, not the type of an argument.
    return {str(key): value for key, value in fields.items()}, text[found.end() :].strip() + "\n"


def join(fields: Mapping[str, object], body: str) -> str:
    """The text that `split` reads back."""
    head = yaml.safe_dump(dict(fields), sort_keys=False, allow_unicode=True, width=1000)
    return f"---\n{head}---\n\n{body.strip()}\n"


def replace_field(text: str, key: str, value: object) -> str:
    """The same text with one field changed or added, and all else as a person wrote it."""
    found = _OPENING.match(text)
    if found is None:
        return join({key: value}, text)
    head = str(found[1])
    new = yaml.safe_dump(value, default_flow_style=True, width=1000).removesuffix("...\n").strip()
    fields = yaml.compose(head, Loader=yaml.SafeLoader)
    pairs = fields.value if isinstance(fields, yaml.MappingNode) else []
    for name, node in pairs:
        if name.value == key:
            start, end = name.end_mark.index, node.end_mark.index
            # A list over several lines ends at the next field: keep the line break before that.
            gap = "\n" if head[start:end].endswith("\n") else ""
            head = f"{head[:start]}: {new}{gap}{head[end:]}"
            break
    else:
        head += f"{key}: {new}\n"
    return text[: found.start(1)] + head + text[found.end(1) :]
