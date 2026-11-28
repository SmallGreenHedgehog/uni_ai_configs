from abc import ABC, abstractmethod

from entities import Pipeline


class PipelinesRepository(ABC):
    @abstractmethod
    def get_pipelines(self) -> list[Pipeline]: ...
