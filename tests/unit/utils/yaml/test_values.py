import yaml

from utils.yaml.values import quote_value_if_needed


def test_keeps_plain_value_unquoted() -> None:
    rendered = quote_value_if_needed("Feature pipeline")

    assert rendered == "Feature pipeline"


def test_quotes_value_with_colon_space() -> None:
    rendered = quote_value_if_needed("Run the feature pipeline: summary")

    assert rendered == '"Run the feature pipeline: summary"'


def test_quotes_empty_value() -> None:
    rendered = quote_value_if_needed("")

    assert rendered == '""'


def test_quotes_value_starting_with_unsafe_character() -> None:
    rendered = quote_value_if_needed("- item")

    assert rendered == '"- item"'


def test_escapes_newlines_within_a_single_line() -> None:
    rendered = quote_value_if_needed("Feature\nname: evil")

    assert "\n" not in rendered
    assert yaml.safe_load(rendered) == "Feature\nname: evil"
