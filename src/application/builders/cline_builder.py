from application.builders.base_config_builder import BaseConfigBuilder
from entities import IgnoreEntry, Role, Rule
from utils.filesystem.directories import replace_dir


class ClineBuilder(BaseConfigBuilder):
    @property
    def _success_message(self) -> str:
        message = "Built Cline config: .cline/skills/, .cline/rules/, .clineignore"
        return message

    def _build_roles(self, roles: list[Role]) -> None:
        skills_dir = self._root_dir / ".cline" / "skills"
        replace_dir(skills_dir)
        for index, role in enumerate(roles, start=1):
            skill_name = self.__build_skill_name(role, index)
            skill_dir = skills_dir / skill_name
            skill_dir.mkdir()
            content = self.__render_skill(role, skill_name)
            (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")

    @staticmethod
    def __build_skill_name(role: Role, index: int) -> str:
        skill_name = f"{index:02d}-{role.slug}"
        return skill_name

    def __render_skill(self, role: Role, skill_name: str) -> str:
        body = f"{role.role_definition}\n\n{role.when_to_use}\n\n{role.custom_instructions}"
        content = self._render_document(skill_name, role.description, body)
        return content

    def _build_rules(self, rules: list[Rule], role_specific_rules: dict[str, list[Rule]]) -> None:
        resolved_rules = self._resolve_rules(rules, role_specific_rules)
        rules_dir = self._root_dir / ".cline" / "rules"
        self._write_rules(resolved_rules, rules_dir)

    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None:
        content = "".join(f"{entry.pattern}\n" for entry in ignore_entries)
        (self._root_dir / ".clineignore").write_text(content, encoding="utf-8")
