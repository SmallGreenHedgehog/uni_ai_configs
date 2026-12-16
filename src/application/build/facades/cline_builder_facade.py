from application.build.builders.cline.ignore import ClineIgnoreBuilder
from application.build.builders.cline.roles import ClineRolesBuilder
from application.build.builders.cline.rules import ClineRulesBuilder
from application.build.builders.cline.skills import ClineSkillsBuilder
from application.build.facades.base.config_builder_facade import BaseConfigBuilderFacade


class ClineBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = ClineRolesBuilder
    _rules_builder_class = ClineRulesBuilder
    _ignore_builder_class = ClineIgnoreBuilder
    _skills_builder_class = ClineSkillsBuilder
    _success_message = "Built Cline config: .cline/skills/, .cline/rules/, .clineignore"
