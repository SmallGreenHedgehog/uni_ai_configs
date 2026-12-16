from utils.yaml.values import quote_value_if_needed


def render_markdown_frontmatter(name: str, description: str) -> str:
    frontmatter = "\n".join(
        [
            "---",
            f"name: {name}",
            f"description: {quote_value_if_needed(description)}",
            "---",
            "",
        ]
    )
    return frontmatter
