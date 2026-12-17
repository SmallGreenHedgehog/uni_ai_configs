from pathlib import Path

from application.build.builders.base.mcp import JsonMCPBuilder
from entities import MCPServer, MCPServerRecord


class ClaudeAgentMCPBuilder(JsonMCPBuilder):
    def _build_record(self, server: MCPServer) -> MCPServerRecord:
        record: MCPServerRecord = {
            "command": server.command,
            "args": list(server.args),
            "env": dict(server.env),
        }
        return record

    def _mcp_file_path(self) -> Path:
        path = self._root_dir / ".mcp.json"
        return path
