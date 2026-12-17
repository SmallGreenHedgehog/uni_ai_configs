from application.build.builders.openhands.ignore import OpenHandsIgnoreBuilder
from application.build.builders.openhands.mcp import OpenHandsMCPBuilder
from application.build.builders.openhands.roles import OpenHandsRolesBuilder
from application.build.builders.openhands.rules import OpenHandsRulesBuilder
from application.build.builders.openhands.skills import OpenHandsSkillsBuilder
from application.build.facades.base.config_builder_facade import BaseConfigBuilderFacade


class OpenHandsBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = OpenHandsRolesBuilder
    _rules_builder_class = OpenHandsRulesBuilder
    _ignore_builder_class = OpenHandsIgnoreBuilder
    _skills_builder_class = OpenHandsSkillsBuilder
    _mcp_builder_class = OpenHandsMCPBuilder
    _success_message = (
        "Built OpenHands config:"
        "\n  .openhands/agents/"
        "\n  .agents/skills/"
        "\n  AGENTS.md"
        "\n  .openhands/hooks.json"
        "\n  .openhands/mcp.json"
    )
