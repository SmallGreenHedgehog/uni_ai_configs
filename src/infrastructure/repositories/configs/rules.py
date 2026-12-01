from pathlib import Path

from application.interfaces.repositories import RulesRepository
from entities import Rule


class MarkdownRulesRepository(RulesRepository):
    def __init__(self, agents_dir: Path) -> None:
        self.__rules_dir = agents_dir / "rules"

    def get_rules(self) -> list[Rule]:
        rules = [
            Rule(filename=path.name, content=path.read_text(encoding="utf-8"))
            for path in sorted(self.__rules_dir.glob("*.md"))
        ]
        return rules

    def get_role_specific_rules(self) -> dict[str, list[Rule]]:
        role_specific_dir = self.__rules_dir / "role-specific"
        rules_by_slug: dict[str, list[Rule]] = {}
        if role_specific_dir.is_dir():
            for role_dir in sorted(role_specific_dir.iterdir()):
                if role_dir.is_dir():
                    rules_by_slug[role_dir.name] = [
                        Rule(filename=path.name, content=path.read_text(encoding="utf-8"))
                        for path in sorted(role_dir.glob("*.md"))
                    ]
        return rules_by_slug
