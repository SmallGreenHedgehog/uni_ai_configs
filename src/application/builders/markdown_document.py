from utils.yaml.values import quote_value_if_needed


class MarkdownDocument:
    @staticmethod
    def with_frontmatter(name: str, description: str, body: str) -> str:
        frontmatter = [
            "---",
            f"name: {name}",
            f"description: {quote_value_if_needed(description)}",
            "---",
            "",
        ]
        content = "\n".join(frontmatter) + body + "\n"
        return content
