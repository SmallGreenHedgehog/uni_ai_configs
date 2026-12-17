from application.build.builders.cline.ignore import ClineIgnoreBuilder
from application.build.builders.cline.mcp import ClineMCPBuilder
from application.build.builders.cline.roles import ClineRolesBuilder
from application.build.builders.cline.rules import ClineRulesBuilder
from application.build.builders.cline.skills import ClineSkillsBuilder
from application.build.facades.base.config_builder_facade import BaseConfigBuilderFacade


class ClineBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = ClineRolesBuilder
    _rules_builder_class = ClineRulesBuilder
    _ignore_builder_class = ClineIgnoreBuilder
    _skills_builder_class = ClineSkillsBuilder
    _mcp_builder_class = ClineMCPBuilder
    _success_message = (
        "Built Cline config:"
        "\n  .cline/skills/"
        "\n  .cline/rules/"
        "\n  .clineignore"
        "\n  .cline/mcp_settings.json"
    )
