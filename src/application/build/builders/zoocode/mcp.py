from pathlib import Path

from application.build.builders.base.mcp import JsonMCPBuilder


class ZooCodeMCPBuilder(JsonMCPBuilder):
    _optional_fields = ("args", "env", "allowed_tools", "disabled", "timeout")
    _field_renames = {"allowed_tools": "alwaysAllow"}

    def _mcp_file_path(self) -> Path:
        path = self._root_dir / ".roo" / "mcp.json"
        return path
