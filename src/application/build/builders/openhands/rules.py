from application.build.builders.interfaces.rules import RulesBuilder
from entities import RuleSets


class OpenHandsRulesBuilder(RulesBuilder):
    def build(self, rule_sets: RuleSets) -> None:
        sections = [rule.content.rstrip() for rule in rule_sets.resolved]
        content = "\n\n".join(sections) + "\n"
        (self._root_dir / "AGENTS.md").write_text(content, encoding="utf-8")
