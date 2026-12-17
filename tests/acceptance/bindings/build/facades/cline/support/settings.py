import shutil
from pathlib import Path

from tests.acceptance.bindings.build.builders.cline.support.expectations.roles import extract_cline_description
from tests.acceptance.bindings.common.support.agent_settings import AgentBuildSettings


class ClineBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        skill_path = next((workspace / ".cline" / "skills").glob("*/SKILL.md"))
        content = skill_path.read_text(encoding="utf-8")
        rendered = extract_cline_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".clineignore"
        return path

    def remove_outputs(self, workspace: Path) -> None:
        shutil.rmtree(workspace / ".cline", ignore_errors=True)
        (workspace / ".clineignore").unlink(missing_ok=True)

    def rules_dir(self, workspace: Path) -> Path:
        rules_dir = workspace / ".cline" / "rules"
        return rules_dir

    def mcp_file_path(self, workspace: Path) -> Path:
        path = workspace / ".cline" / "mcp_settings.json"
        return path

    def skills_dir(self, workspace: Path) -> Path:
        skills_dir = workspace / ".cline" / "skills"
        return skills_dir
