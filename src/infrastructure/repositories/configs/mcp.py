import json
from pathlib import Path

from application.contracts.repositories import MCPConfigRepository
from entities import MCPConfig, MCPServer


class JsonMCPConfigRepository(MCPConfigRepository):
    def __init__(self, agents_dir: Path) -> None:
        self.__mcp_path = agents_dir / "mcp.json"

    def get_mcp_config(self) -> MCPConfig:
        servers: list[MCPServer] = []
        if self.__mcp_path.is_file():
            document = json.loads(self.__mcp_path.read_text(encoding="utf-8"))
            entries = document.get("mcpServers", {})
            servers = [self.__build_server(name, entry) for name, entry in entries.items()]
        mcp_config = MCPConfig(servers=servers)
        return mcp_config

    @staticmethod
    def __build_server(name: str, entry: dict) -> MCPServer:
        server = MCPServer(
            name=name,
            command=entry.get("command", ""),
            args=list(entry.get("args", [])),
            env=dict(entry.get("env", {})),
            allowed_tools=list(entry.get("alwaysAllow", [])),
            disabled=bool(entry.get("disabled", False)),
            timeout=entry.get("timeout"),
        )
        return server
