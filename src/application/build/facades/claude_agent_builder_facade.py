from application.build.builders.claude_agent.ignore import ClaudeAgentIgnoreBuilder
from application.build.builders.claude_agent.mcp import ClaudeAgentMCPBuilder
from application.build.builders.claude_agent.roles import ClaudeAgentRolesBuilder
from application.build.builders.claude_agent.rules import ClaudeAgentRulesBuilder
from application.build.builders.claude_agent.skills import ClaudeAgentSkillsBuilder
from application.build.facades.base.config_builder_facade import BaseConfigBuilderFacade


class ClaudeAgentBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = ClaudeAgentRolesBuilder
    _rules_builder_class = ClaudeAgentRulesBuilder
    _ignore_builder_class = ClaudeAgentIgnoreBuilder
    _skills_builder_class = ClaudeAgentSkillsBuilder
    _mcp_builder_class = ClaudeAgentMCPBuilder
    _success_message = (
        "Built Claude Agent config:"
        "\n  .claude/agents/"
        "\n  .claude/skills/"
        "\n  .claude/rules/"
        "\n  .claudeignore"
        "\n  .mcp.json"
    )
