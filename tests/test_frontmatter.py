"""The part of a ticket that factory writes to, which a person wrote."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from ontofora_factory.tickets.frontmatter import join, replace_field, split

WORDS = st.text(st.characters(codec="utf-8", exclude_categories=["C", "Z"]), min_size=1)
FIELDS = st.dictionaries(WORDS, WORDS | st.integers() | st.lists(WORDS))


@given(FIELDS.filter(bool), WORDS)
def test_what_is_joined_splits_again(fields: dict[str, object], body: str) -> None:
    assert split(join(fields, body)) == (fields, f"{body}\n")


@given(FIELDS.filter(bool), st.lists(WORDS), st.lists(WORDS))
def test_replacing_a_field_leaves_the_others(
    fields: dict[str, object], before: list[str], after: list[str]
) -> None:
    text = join({**fields, "labels": before}, "Text.")

    assert split(replace_field(text, "labels", after)) == ({**fields, "labels": after}, "Text.\n")


def test_replacing_a_field_keeps_how_a_person_wrote_the_rest() -> None:
    text = "---\nlabels:\n  - a\n  - b\nstate: open # or closed\n---\n\n---\n"

    assert replace_field(text, "labels", ["c"]) == (
        "---\nlabels: [c]\nstate: open # or closed\n---\n\n---\n"
    )


@pytest.mark.parametrize(
    "text", ["No fields.", "---\n---\n", "---\n- a\n---\n", "---\na: [\n---\n"]
)
def test_what_has_no_fields_says_so(text: str) -> None:
    with pytest.raises(ValueError, match="frontmatter"):
        split(text)
