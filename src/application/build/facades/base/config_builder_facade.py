from pathlib import Path

from application.build.builders.base.ignore import IgnoreBuilder
from application.build.builders.base.mcp import MCPBuilder
from application.build.builders.base.roles import RoleBuilder
from application.build.builders.base.rules import RulesBuilder
from application.build.builders.base.skills import SkillsBuilder
from application.repository_set import RepositorySet
from entities import Role, Rule, RuleSets


class BaseConfigBuilderFacade:
    _roles_builder_class: type[RoleBuilder]
    _rules_builder_class: type[RulesBuilder]
    _ignore_builder_class: type[IgnoreBuilder]
    _skills_builder_class: type[SkillsBuilder]
    _mcp_builder_class: type[MCPBuilder]
    _success_message: str

    _required_attribute_names = (
        "_roles_builder_class",
        "_rules_builder_class",
        "_ignore_builder_class",
        "_skills_builder_class",
        "_mcp_builder_class",
        "_success_message",
    )

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        cls.__validate_builder_class_attributes()

    def __init__(
        self,
        root_dir: Path,
        repository_set: RepositorySet,
        role_specific_rules_merge_mode: str,
    ) -> None:
        self.__validate_builder_class_attributes()
        self._repository_set = repository_set
        self._role_specific_rules_merge_mode = role_specific_rules_merge_mode
        self.__init_builders(root_dir)

    @classmethod
    def __validate_builder_class_attributes(cls) -> None:
        for attribute in cls._required_attribute_names:
            if getattr(cls, attribute, None) is None:
                raise TypeError(f"Missing required attribute {attribute}")

    def __init_builders(self, root_dir: Path) -> None:
        self.__roles_builder = self._roles_builder_class(root_dir)
        self.__rules_builder = self._rules_builder_class(root_dir)
        self.__ignore_builder = self._ignore_builder_class(root_dir)
        self.__skills_builder = self._skills_builder_class(root_dir)
        self.__mcp_builder = self._mcp_builder_class(root_dir)

    def build(self) -> str:
        roles = self._repository_set.get_roles()
        self.__roles_builder.build(roles)

        rule_sets = self.__combine_rule_sets(roles)
        self.__rules_builder.build(rule_sets)

        ignore_entries = self._repository_set.get_ignore_entries()
        self.__ignore_builder.build(ignore_entries)

        skills = self._repository_set.get_skills()
        self.__skills_builder.build(skills)

        mcp_config = self._repository_set.get_mcp_config()
        self.__mcp_builder.build(mcp_config)

        message = self._success_message
        return message

    def __combine_rule_sets(self, roles: list[Role]) -> RuleSets:
        general_rules = self._repository_set.get_rules()
        repository_role_specific_rules = self._repository_set.get_role_specific_rules()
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
