from pathlib import Path

from application.builders.base_config_builder import BaseConfigBuilder
from entities import IgnoreEntry, Role, Rule
from utils.filesystem.directories import replace_dir
from utils.yaml.values import quote_value_if_needed


class ClaudeAgentBuilder(BaseConfigBuilder):
    @property
    def _success_message(self) -> str:
        message = "Built Claude Agent config: .claude/agents/, .claude/rules/, .claudeignore, .claude/commands/"
        return message

    def _build_roles(self, roles: list[Role]) -> None:
        agents_dir = self._root_dir / ".claude" / "agents"
        replace_dir(agents_dir)
        agent_names = self._pipeline_agent_names(roles)
        for role in roles:
            agent_name = agent_names[role.slug]
            content = self.__render_agent(role, agent_name)
            (agents_dir / f"{agent_name}.md").write_text(content, encoding="utf-8")

    @staticmethod
    def _pipeline_agent_names(roles: list[Role]) -> dict[str, str]:
        agent_names = {role.slug: f"{index:02d}-{role.slug}" for index, role in enumerate(roles, start=1)}
        return agent_names

    @staticmethod
    def __render_agent(role: Role, agent_name: str) -> str:
        frontmatter = [
            "---",
            f"name: {agent_name}",
            f"description: {quote_value_if_needed(role.description)}",
            "---",
            "",
        ]
        body = f"{role.role_definition}\n\n{role.when_to_use}\n\n{role.custom_instructions}"
        content = "\n".join(frontmatter) + body + "\n"
        return content

    def _build_rules(self, rules: list[Rule]) -> None:
        rules_dir = self._root_dir / ".claude" / "rules"
        replace_dir(rules_dir)
        for rule in rules:
            (rules_dir / rule.filename).write_text(rule.content, encoding="utf-8")

    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None:
        content = "".join(f"{entry.pattern}\n" for entry in ignore_entries)
        (self._root_dir / ".claudeignore").write_text(content, encoding="utf-8")

    @property
    def _pipelines_dir(self) -> Path:
        pipelines_dir = self._root_dir / ".claude" / "commands"
        return pipelines_dir

    @property
    def _pipeline_delegation_instruction(self) -> str:
        instruction = (
            "Delegate each call step to the matching sub-agent with the Task tool, "
            "using the agent name exactly as shown in the Agent field. "
            "When a step is a fork, start all of its branches together and follow its Mode and Selection lines."
        )
        return instruction
