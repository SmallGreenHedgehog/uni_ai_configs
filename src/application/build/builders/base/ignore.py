from abc import ABC, abstractmethod
from pathlib import Path

from entities import IgnoreEntry


class IgnoreBuilder(ABC):
    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir

    @abstractmethod
    def build(self, entries: list[IgnoreEntry]) -> None: ...


class NullIgnoreBuilder(IgnoreBuilder):
    def build(self, entries: list[IgnoreEntry]) -> None:
        pass
