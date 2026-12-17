import shutil
from pathlib import Path

from tests.acceptance.bindings.build.builders.claude_agent.support.expectations.roles import extract_claude_description
from tests.acceptance.bindings.common.support.agent_settings import AgentBuildSettings


class ClaudeAgentBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        agent_path = next((workspace / ".claude" / "agents").glob("*.md"))
        content = agent_path.read_text(encoding="utf-8")
        rendered = extract_claude_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".claudeignore"
        return path

    def remove_outputs(self, workspace: Path) -> None:
        shutil.rmtree(workspace / ".claude", ignore_errors=True)
        (workspace / ".claudeignore").unlink(missing_ok=True)
        (workspace / ".mcp.json").unlink(missing_ok=True)

    def mcp_file_path(self, workspace: Path) -> Path:
        path = workspace / ".mcp.json"
        return path

    def rules_dir(self, workspace: Path) -> Path:
        rules_dir = workspace / ".claude" / "rules"
        return rules_dir

    def skills_dir(self, workspace: Path) -> Path:
        skills_dir = workspace / ".claude" / "skills"
        return skills_dir
