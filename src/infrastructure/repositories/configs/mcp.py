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
        values: dict[str, object] = {
            "name": name,
            "command": entry.get("command", ""),
        }
        optional_fields = {
            "args": "args",
            "env": "env",
            "alwaysAllow": "allowed_tools",
            "disabled": "disabled",
            "timeout": "timeout",
        }
        for entry_key, field_name in optional_fields.items():
            if entry.get(entry_key) is not None:
                values[field_name] = entry[entry_key]
        server = MCPServer(**values)
        return server
