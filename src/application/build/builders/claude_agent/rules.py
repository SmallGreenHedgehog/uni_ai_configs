from application.build.builders.interfaces.rules import RulesBuilder
from entities import RuleSets
from utils.filesystem.rules import replace_rule_files


class ClaudeAgentRulesBuilder(RulesBuilder):
    def build(self, rule_sets: RuleSets) -> None:
        replace_rule_files(rule_sets.resolved, self._root_dir / ".claude" / "rules")
