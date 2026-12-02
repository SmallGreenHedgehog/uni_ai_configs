import shutil
from pathlib import Path

from application.builders.base_config_builder import BaseConfigBuilder
from entities import IgnoreEntry, Role, Rule
from utils.yaml.values import quote_value_if_needed


class ZooCodeBuilder(BaseConfigBuilder):
    @property
    def _success_message(self) -> str:
        message = "Built Zoo Code config: .roomodes, .roo/rules/, .rooignore"
        return message

    def _build_roles(self, roles: list[Role]) -> None:
        lines = ["customModes:"]
        for role in roles:
            lines.extend(self.__render_role(role))
        rendered = "\n".join(lines) + "\n"
        (self._root_dir / ".roomodes").write_text(rendered, encoding="utf-8")

    def __render_role(self, role: Role) -> list[str]:
        lines = [
            f"  - slug: {role.slug}",
            f"    name: {role.name}",
            f"    description: {quote_value_if_needed(role.description)}",
            f"    roleDefinition: {quote_value_if_needed(role.role_definition)}",
            f"    whenToUse: {quote_value_if_needed(role.when_to_use)}",
            "    customInstructions: |-",
        ]
        lines.extend(self.__render_instructions(role.custom_instructions))
        lines.append("    groups:")
        lines.extend(f"      - {group}" for group in role.groups)
        lines.append(f"    source: {role.source}")
        return lines

    @staticmethod
    def __render_instructions(value: str) -> list[str]:
        lines = []
        for line in value.splitlines():
            if line:
                lines.append(f"      {line}")
            else:
                lines.append("")
        return lines

    def _build_rules(self, rules: list[Rule], role_specific_rules: dict[str, list[Rule]]) -> None:
        self.__build_general_rules(rules)
        self.__build_role_specific_rules(role_specific_rules)

    def __build_general_rules(self, rules: list[Rule]) -> None:
        rules_dir = self._root_dir / ".roo" / "rules"
        self._write_rules(rules, rules_dir)

    def __build_role_specific_rules(self, role_specific_rules: dict[str, list[Rule]]) -> None:
        roles = self._roles_repository.get_roles()
        role_slugs = [role.slug for role in roles]
        roo_dir = self._root_dir / ".roo"
        self.__remove_stale_rule_dirs(roo_dir, role_slugs, role_specific_rules)
        for slug in role_slugs:
            rules = role_specific_rules.get(slug)
            if rules:
                rules_dir = roo_dir / f"rules-{slug}"
                self._write_rules(rules, rules_dir)

    @staticmethod
    def __remove_stale_rule_dirs(
        roo_dir: Path,
        role_slugs: list[str],
        role_specific_rules: dict[str, list[Rule]],
    ) -> None:
        if not roo_dir.is_symlink():
            for slug in role_slugs:
                stale_dir = roo_dir / f"rules-{slug}"
                if stale_dir.is_dir() and not role_specific_rules.get(slug):
                    shutil.rmtree(stale_dir)

    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None:
        content = "".join(f"{entry.pattern}\n" for entry in ignore_entries)
        (self._root_dir / ".rooignore").write_text(content, encoding="utf-8")
