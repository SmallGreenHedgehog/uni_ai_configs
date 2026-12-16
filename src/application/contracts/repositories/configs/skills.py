from abc import ABC, abstractmethod

from entities import Skill


class SkillsRepository(ABC):
    @abstractmethod
    def get_skills(self) -> list[Skill]: ...
