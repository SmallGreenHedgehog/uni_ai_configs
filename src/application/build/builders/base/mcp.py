import json
from abc import ABC, abstractmethod
from pathlib import Path

from entities import MCPConfig, MCPServer, MCPServerRecord


class MCPBuilder(ABC):
    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir

    @abstractmethod
    def build(self, mcp_config: MCPConfig) -> None: ...


class NullMCPBuilder(MCPBuilder):
    def build(self, mcp_config: MCPConfig) -> None:
        pass


class JsonMCPBuilder(MCPBuilder):
    def build(self, mcp_config: MCPConfig) -> None:
        if mcp_config.servers:
            document = self._build_document(mcp_config)
            path = self._mcp_file_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            content = json.dumps(document, indent=2)
            path.write_text(content, encoding="utf-8")

    def _build_document(self, mcp_config: MCPConfig) -> dict[str, dict[str, MCPServerRecord]]:
        servers = {server.name: self._build_record(server) for server in mcp_config.servers}
        document = {"mcpServers": servers}
        return document

    @abstractmethod
    def _build_record(self, server: MCPServer) -> MCPServerRecord: ...

    @abstractmethod
    def _mcp_file_path(self) -> Path: ...
