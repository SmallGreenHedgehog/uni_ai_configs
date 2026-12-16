from utils.markdown.frontmatter import parse_markdown_frontmatter


def test_parse_markdown_frontmatter_returns_metadata_and_body() -> None:
    content = "---\nname: code-review\ndescription: Reviews code changes\n---\n\nBody\n"

    metadata, body = parse_markdown_frontmatter(content)

    assert metadata == {"name": "code-review", "description": "Reviews code changes"}
    assert body == "Body"


def test_parse_markdown_frontmatter_handles_quoted_description() -> None:
    content = '---\nname: code-review\ndescription: "a: b"\n---\n\nBody\n'

    metadata, body = parse_markdown_frontmatter(content)

    assert metadata["description"] == "a: b"
    assert body == "Body"
