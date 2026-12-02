from pathlib import Path

from entities import Rule
from utils.filesystem.directories import replace_dir


class RuleFiles:
    @staticmethod
    def replace(rules: list[Rule], rules_dir: Path) -> None:
        replace_dir(rules_dir)
        for rule in rules:
            (rules_dir / rule.filename).write_text(rule.content, encoding="utf-8")
