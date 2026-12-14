from application.build.builders.openhands.ignore import OpenHandsIgnoreBuilder
from application.build.builders.openhands.roles import OpenHandsRolesBuilder
from application.build.builders.openhands.rules import OpenHandsRulesBuilder
from application.build.facades.base_config_builder_facade import BaseConfigBuilderFacade


class OpenHandsBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = OpenHandsRolesBuilder
    _rules_builder_class = OpenHandsRulesBuilder
    _ignore_builder_class = OpenHandsIgnoreBuilder
    _success_message = "Built OpenHands config: .openhands/agents/, AGENTS.md, .openhands/hooks.json"
