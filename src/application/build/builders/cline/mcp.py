from pathlib import Path

from application.build.builders.base.mcp import JsonMCPBuilder


class ClineMCPBuilder(JsonMCPBuilder):
    _optional_fields = ("args", "env", "allowed_tools", "disabled", "timeout")
    _field_renames = {"allowed_tools": "autoApprove"}

    def _mcp_file_path(self) -> Path:
        path = self._root_dir / ".cline" / "mcp_settings.json"
        return path
