from application.build.builders.codex.ignore import CodexIgnoreBuilder
from application.build.builders.codex.mcp import CodexMCPBuilder
from application.build.builders.codex.roles import CodexRolesBuilder
from application.build.builders.codex.rules import CodexRulesBuilder
from application.build.builders.codex.skills import CodexSkillsBuilder
from application.build.facades.base.config_builder_facade import BaseConfigBuilderFacade


class CodexBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = CodexRolesBuilder
    _rules_builder_class = CodexRulesBuilder
    _ignore_builder_class = CodexIgnoreBuilder
    _skills_builder_class = CodexSkillsBuilder
    _mcp_builder_class = CodexMCPBuilder
    _success_message = (
        "Built Codex config:"
        "\n  AGENTS.md"
        "\n  .codex/config.toml"
        "\n  .agents/skills/"
        "\n  .codexignore"
    )
