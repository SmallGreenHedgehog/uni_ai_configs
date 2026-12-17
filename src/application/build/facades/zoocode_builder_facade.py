from application.build.builders.zoocode.ignore import ZooCodeIgnoreBuilder
from application.build.builders.zoocode.mcp import ZooCodeMCPBuilder
from application.build.builders.zoocode.roles import ZooCodeRolesBuilder
from application.build.builders.zoocode.rules import ZooCodeRulesBuilder
from application.build.builders.zoocode.skills import ZooCodeSkillsBuilder
from application.build.facades.base.config_builder_facade import BaseConfigBuilderFacade


class ZooCodeBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = ZooCodeRolesBuilder
    _rules_builder_class = ZooCodeRulesBuilder
    _ignore_builder_class = ZooCodeIgnoreBuilder
    _skills_builder_class = ZooCodeSkillsBuilder
    _mcp_builder_class = ZooCodeMCPBuilder
    _success_message = (
        "Built Zoo Code config:"
        "\n  .roomodes"
        "\n  .roo/skills/"
        "\n  .roo/rules/"
        "\n  .rooignore"
        "\n  .roo/mcp.json"
    )
