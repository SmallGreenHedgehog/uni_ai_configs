from application.builders.base_config_builder import BaseConfigBuilder
from entities import IgnoreEntry, Role, Rule
from utils.filesystem.directories import replace_dir


class ClaudeAgentBuilder(BaseConfigBuilder):
    @property
    def _success_message(self) -> str:
        message = "Built Claude Agent config: .claude/agents/, .claude/rules/, .claudeignore"
        return message

    def _build_roles(self, roles: list[Role]) -> None:
        agents_dir = self._root_dir / ".claude" / "agents"
        replace_dir(agents_dir)
        for index, role in enumerate(roles, start=1):
            agent_name = self.__build_agent_name(role, index)
            content = self.__render_agent(role, agent_name)
            (agents_dir / f"{agent_name}.md").write_text(content, encoding="utf-8")

    @staticmethod
    def __build_agent_name(role: Role, index: int) -> str:
        agent_name = f"{index:02d}-{role.slug}"
        return agent_name

    def __render_agent(self, role: Role, agent_name: str) -> str:
        body = f"{role.role_definition}\n\n{role.when_to_use}\n\n{role.custom_instructions}"
        content = self._render_document(agent_name, role.description, body)
        return content

    def _build_rules(self, rules: list[Rule], role_specific_rules: dict[str, list[Rule]]) -> None:
        resolved_rules = self._resolve_rules(rules, role_specific_rules)
        rules_dir = self._root_dir / ".claude" / "rules"
        self._write_rules(resolved_rules, rules_dir)

    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None:
        content = "".join(f"{entry.pattern}\n" for entry in ignore_entries)
        (self._root_dir / ".claudeignore").write_text(content, encoding="utf-8")
