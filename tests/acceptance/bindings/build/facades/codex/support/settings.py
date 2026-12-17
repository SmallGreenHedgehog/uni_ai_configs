import shutil
from pathlib import Path

from tests.acceptance.bindings.build.facades.codex.support.clients import CodexConfigFileClient
from tests.acceptance.bindings.common.support.agent_settings import AgentBuildSettings


class CodexBuildSettings(AgentBuildSettings):
    def __init__(self) -> None:
        self._config_file_client = CodexConfigFileClient()

    def rendered_description(self, workspace: Path) -> str:
        agents = self._config_file_client.read(workspace / ".codex" / "config.toml")
        rendered = agents[0]["description"]
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".codexignore"
        return path

    def remove_outputs(self, workspace: Path) -> None:
        shutil.rmtree(workspace / ".agents" / "skills", ignore_errors=True)
        shutil.rmtree(workspace / ".codex", ignore_errors=True)
        (workspace / "AGENTS.md").unlink(missing_ok=True)
        (workspace / ".codexignore").unlink(missing_ok=True)

    def skills_dir(self, workspace: Path) -> Path:
        skills_dir = workspace / ".agents" / "skills"
        return skills_dir

    def mcp_file_path(self, workspace: Path) -> Path:
        path = workspace / ".codex" / "config.toml"
        return path

    def read_mcp_servers(self, workspace: Path) -> dict[str, dict]:
        path = self.mcp_file_path(workspace)
        servers: dict[str, dict] = {}
        if path.is_file():
            servers = self._config_file_client.read_mcp_servers(path)
        return servers

    def generated_rules_text(self, workspace: Path) -> str:
        text = (workspace / "AGENTS.md").read_text(encoding="utf-8")
        return text
