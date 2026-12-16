from abc import ABC, abstractmethod
from pathlib import Path

from entities import Skill


class SkillsBuilder(ABC):
    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir

    @abstractmethod
    def build(self, skills: list[Skill]) -> None: ...


class NullSkillsBuilder(SkillsBuilder):
    def build(self, skills: list[Skill]) -> None:
        pass
