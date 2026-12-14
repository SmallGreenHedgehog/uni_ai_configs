import shutil

from application.build.builders.interfaces.rules import RulesBuilder
from entities import RuleSets
from utils.filesystem.rules import replace_rule_files


class ZooCodeRulesBuilder(RulesBuilder):
    def build(self, rule_sets: RuleSets) -> None:
        replace_rule_files(rule_sets.general, self._root_dir / ".roo" / "rules")
        roo_dir = self._root_dir / ".roo"
        if not roo_dir.is_symlink():
            for slug, rules in rule_sets.role_specific.items():
                outdated_dir = roo_dir / f"rules-{slug}"
                if outdated_dir.is_dir() and not rules:
                    shutil.rmtree(outdated_dir)
        for slug, rules in rule_sets.role_specific.items():
            if rules:
                replace_rule_files(rules, roo_dir / f"rules-{slug}")
