from abc import ABC, abstractmethod
from pathlib import Path

from application.builders.rule_sets import RuleSets
from application.interfaces.repositories import (
    IgnoreRepository,
    RolesRepository,
    RulesRepository,
)
from entities import IgnoreEntry, Role, Rule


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

        rule_sets = self.__collect_rule_sets(roles)
        self._build_rules(rule_sets)

        ignore_entries = self._ignore_repository.get_ignore_entries()
        self._build_ignore(ignore_entries)

        message = self._success_message
        return message

    def __collect_rule_sets(self, roles: list[Role]) -> RuleSets:
        general_rules = self._rules_repository.get_rules()
        repository_role_specific_rules = self._rules_repository.get_role_specific_rules()
        role_specific_rules = {
            role.slug: repository_role_specific_rules.get(role.slug, []) for role in roles
        }
        resolved_rules = self._resolve_rules(general_rules, role_specific_rules)
        rule_sets = RuleSets(
            general=general_rules,
            role_specific=role_specific_rules,
            resolved=resolved_rules,
        )
        return rule_sets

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

    @abstractmethod
    def _build_roles(self, roles: list[Role]) -> None: ...

    @abstractmethod
    def _build_rules(self, rule_sets: RuleSets) -> None: ...

    @abstractmethod
    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None: ...

    @property
    @abstractmethod
    def _success_message(self) -> str: ...
