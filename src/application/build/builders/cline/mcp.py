from pathlib import Path

from application.build.builders.base.mcp import JsonMCPBuilder
from entities import MCPServer, MCPServerRecord


class ClineMCPBuilder(JsonMCPBuilder):
    def _build_record(self, server: MCPServer) -> MCPServerRecord:
        record: MCPServerRecord = {
            "command": server.command,
            "args": list(server.args),
            "env": dict(server.env),
            "autoApprove": list(server.allowed_tools),
            "disabled": server.disabled,
            "timeout": server.timeout,
        }
        return record

    def _mcp_file_path(self) -> Path:
        path = self._root_dir / ".cline" / "mcp_settings.json"
        return path
