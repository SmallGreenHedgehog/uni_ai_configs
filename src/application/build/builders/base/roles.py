from abc import ABC, abstractmethod
from pathlib import Path

from entities import Role


class RoleBuilder(ABC):
    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir

    @abstractmethod
    def build(self, roles: list[Role]) -> None: ...


class NullRoleBuilder(RoleBuilder):
    def build(self, roles: list[Role]) -> None:
        pass
