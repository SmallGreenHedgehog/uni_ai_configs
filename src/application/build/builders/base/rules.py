from abc import ABC, abstractmethod
from pathlib import Path

from entities import RuleSets


class RulesBuilder(ABC):
    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir

    @abstractmethod
    def build(self, rule_sets: RuleSets) -> None: ...


class NullRulesBuilder(RulesBuilder):
    def build(self, rule_sets: RuleSets) -> None:
        pass
