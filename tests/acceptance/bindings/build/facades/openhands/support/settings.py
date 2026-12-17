import shutil
from pathlib import Path

from tests.acceptance.bindings.build.builders.openhands.support.expectations.roles import extract_openhands_description
from tests.acceptance.bindings.common.support.agent_settings import AgentBuildSettings


class OpenHandsBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        agent_path = next((workspace / ".openhands" / "agents").glob("*.md"))
        content = agent_path.read_text(encoding="utf-8")
        rendered = extract_openhands_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".openhands" / "hooks.json"
        return path

    def remove_outputs(self, workspace: Path) -> None:
        shutil.rmtree(workspace / ".agents" / "skills", ignore_errors=True)
        shutil.rmtree(workspace / ".openhands", ignore_errors=True)
        (workspace / "AGENTS.md").unlink(missing_ok=True)

    def skills_dir(self, workspace: Path) -> Path:
        skills_dir = workspace / ".agents" / "skills"
        return skills_dir

    def mcp_file_path(self, workspace: Path) -> Path:
        path = workspace / ".openhands" / "mcp.json"
        return path

    def generated_rules_text(self, workspace: Path) -> str:
        text = (workspace / "AGENTS.md").read_text(encoding="utf-8")
        return text
