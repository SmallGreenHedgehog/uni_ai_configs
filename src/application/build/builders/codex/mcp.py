from pathlib import Path

import tomlkit

from application.build.builders.base.mcp import MCPBuilder
from entities import MCPConfig, MCPServer


class CodexMCPBuilder(MCPBuilder):
    _optional_fields = ("args", "env", "allowed_tools", "timeout")
    _field_renames = {
        "allowed_tools": "enabled_tools",
        "timeout": "startup_timeout_sec",
    }

    def build(self, mcp_config: MCPConfig) -> None:
        if mcp_config.servers:
            path = self._root_dir / ".codex" / "config.toml"
            document = self.__load_document(path)
            servers = self.__build_servers(mcp_config)
            document["mcp_servers"] = servers
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(tomlkit.dumps(document), encoding="utf-8")

    @staticmethod
    def __load_document(path: Path) -> tomlkit.TOMLDocument:
        document = tomlkit.document()
        if path.is_file():
            document = tomlkit.parse(path.read_text(encoding="utf-8"))
        return document

    def __build_servers(self, mcp_config: MCPConfig) -> tomlkit.items.Table:
        servers = tomlkit.table()
        for server in mcp_config.servers:
            servers.add(server.name, self.__build_server_table(server))
        return servers

    @staticmethod
    def __build_server_table(server: MCPServer) -> tomlkit.items.Table:
        table = tomlkit.table()
        table["command"] = server.command
        provided_fields = server.model_dump(
            exclude={"name", "command"},
            exclude_unset=True,
            exclude_none=True,
        )
        for source_field in CodexMCPBuilder._optional_fields:
            if source_field in provided_fields:
                target_field = CodexMCPBuilder._field_renames.get(source_field, source_field)
                table[target_field] = provided_fields[source_field]
        if "disabled" in provided_fields:
            table["enabled"] = not provided_fields["disabled"]
        return table
