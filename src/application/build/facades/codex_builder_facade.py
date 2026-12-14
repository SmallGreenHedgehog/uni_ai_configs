from application.build.builders.codex.ignore import CodexIgnoreBuilder
from application.build.builders.codex.roles import CodexRolesBuilder
from application.build.builders.codex.rules import CodexRulesBuilder
from application.build.facades.base_config_builder_facade import BaseConfigBuilderFacade


class CodexBuilderFacade(BaseConfigBuilderFacade):
    _roles_builder_class = CodexRolesBuilder
    _rules_builder_class = CodexRulesBuilder
    _ignore_builder_class = CodexIgnoreBuilder
    _success_message = "Built Codex config: AGENTS.md, .codex/config.toml, .codexignore"
