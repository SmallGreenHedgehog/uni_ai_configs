from abc import ABC, abstractmethod

from entities import MCPConfig


class MCPConfigRepository(ABC):
    @abstractmethod
    def get_mcp_config(self) -> MCPConfig: ...
