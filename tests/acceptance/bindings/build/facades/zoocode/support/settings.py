import shutil
from pathlib import Path

from tests.acceptance.bindings.build.builders.zoocode.support.expectations.roles import extract_roomodes_description
from tests.acceptance.bindings.common.support.agent_settings import AgentBuildSettings
from tests.acceptance.bindings.common.support.rules_source import read_directory_files


class ZooCodeBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        content = (workspace / ".roomodes").read_text(encoding="utf-8")
        rendered = extract_roomodes_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".rooignore"
        return path

    def remove_outputs(self, workspace: Path) -> None:
        (workspace / ".roomodes").unlink(missing_ok=True)
        shutil.rmtree(workspace / ".roo", ignore_errors=True)
        (workspace / ".rooignore").unlink(missing_ok=True)

    def rules_dir(self, workspace: Path) -> Path:
        rules_dir = workspace / ".roo" / "rules"
        return rules_dir

    def skills_dir(self, workspace: Path) -> Path:
        skills_dir = workspace / ".roo" / "skills"
        return skills_dir

    def role_specific_rules_dir(self, workspace: Path, slug: str) -> Path:
        rules_dir = workspace / ".roo" / f"rules-{slug}"
        return rules_dir

    def mcp_file_path(self, workspace: Path) -> Path:
        path = workspace / ".roo" / "mcp.json"
        return path

    def generated_rules_text(self, workspace: Path) -> str:
        roo_dir = workspace / ".roo"
        texts: list[str] = []
        for rules_dir in sorted(roo_dir.glob("rules*")):
            if rules_dir.is_dir():
                files = read_directory_files(rules_dir)
                texts.extend(files.values())
        text = "\n\n".join(texts)
        return text
