from pathlib import Path

from entities import Rule
from utils.filesystem.directories import replace_dir


class RulesWriter:
    @staticmethod
    def write_directory(rules: list[Rule], rules_dir: Path) -> None:
        replace_dir(rules_dir)
        for rule in rules:
            (rules_dir / rule.filename).write_text(rule.content, encoding="utf-8")

    @staticmethod
    def render_document(rules: list[Rule]) -> str:
        sections = [rule.content.rstrip() for rule in rules]
        content = "\n\n".join(sections) + "\n"
        return content
