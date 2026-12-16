import re

import yaml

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


def parse_markdown_frontmatter(content: str) -> tuple[dict, str]:
    parts = re.split(r"^---[ \t]*$", content, maxsplit=2, flags=re.MULTILINE)
    frontmatter = parts[1].strip("\n") if len(parts) > 1 else ""
    metadata = yaml.safe_load(frontmatter) or {}
    body = parts[2].strip("\n") if len(parts) > 2 else ""
    document = (metadata, body)
    return document
