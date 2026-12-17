from pathlib import Path

from application.build.builders.base.mcp import JsonMCPBuilder


class OpenHandsMCPBuilder(JsonMCPBuilder):
    _optional_fields = ("args", "env", "timeout")

    def _mcp_file_path(self) -> Path:
        path = self._root_dir / ".openhands" / "mcp.json"
        return path
