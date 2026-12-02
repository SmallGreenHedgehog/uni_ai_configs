from abc import ABC, abstractmethod
from pathlib import Path

from application.interfaces.repositories import (
    IgnoreRepository,
    RolesRepository,
    RulesRepository,
)
from entities import IgnoreEntry, Role, Rule
from utils.filesystem.directories import replace_dir
from utils.yaml.values import quote_value_if_needed


class BaseConfigBuilder(ABC):
    def __init__(
        self,
        root_dir: Path,
        roles_repository: RolesRepository,
        rules_repository: RulesRepository,
        ignore_repository: IgnoreRepository,
        role_specific_rules_merge_mode: str,
    ) -> None:
        self._root_dir = root_dir
        self._roles_repository = roles_repository
        self._rules_repository = rules_repository
        self._ignore_repository = ignore_repository
        self._role_specific_rules_merge_mode = role_specific_rules_merge_mode

    def build(self) -> str:
        roles = self._roles_repository.get_roles()
        self._build_roles(roles)

        role_slugs = {role.slug for role in roles}
        rules = self._rules_repository.get_rules()
        role_specific_rules = self._rules_repository.get_role_specific_rules()
        known_role_specific_rules = {
            slug: rules_for_role
            for slug, rules_for_role in role_specific_rules.items()
            if slug in role_slugs
        }
        self._build_rules(rules, known_role_specific_rules)

        ignore_entries = self._ignore_repository.get_ignore_entries()
        self._build_ignore(ignore_entries)

        message = self._success_message
        return message

    def _resolve_rules(
        self,
        rules: list[Rule],
        role_specific_rules: dict[str, list[Rule]],
    ) -> list[Rule]:
        if self._role_specific_rules_merge_mode == "Skip":
            resolved_rules = list(rules)
        else:
            merged_rules: dict[str, Rule] = {rule.filename: rule for rule in rules}
            for rules_for_role in role_specific_rules.values():
                for rule in rules_for_role:
                    merged_rules.setdefault(rule.filename, rule)
            resolved_rules = sorted(merged_rules.values(), key=lambda rule: rule.filename)
        return resolved_rules

    @staticmethod
    def _write_rules(rules: list[Rule], rules_dir: Path) -> None:
        replace_dir(rules_dir)
        for rule in rules:
            (rules_dir / rule.filename).write_text(rule.content, encoding="utf-8")

    @staticmethod
    def _render_document(name: str, description: str, body: str) -> str:
        frontmatter = [
            "---",
            f"name: {name}",
            f"description: {quote_value_if_needed(description)}",
            "---",
            "",
        ]
        content = "\n".join(frontmatter) + body + "\n"
        return content

    @abstractmethod
    def _build_roles(self, roles: list[Role]) -> None: ...

    @abstractmethod
    def _build_rules(self, rules: list[Rule], role_specific_rules: dict[str, list[Rule]]) -> None: ...

    @abstractmethod
    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None: ...

    @property
    @abstractmethod
    def _success_message(self) -> str: ...
