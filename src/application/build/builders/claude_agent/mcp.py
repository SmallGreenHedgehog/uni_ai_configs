from pathlib import Path

from application.build.builders.base.mcp import JsonMCPBuilder


class ClaudeAgentMCPBuilder(JsonMCPBuilder):
    _optional_fields = ("args", "env")

    def _mcp_file_path(self) -> Path:
        path = self._root_dir / ".mcp.json"
        return path
