from abc import ABC, abstractmethod
from pathlib import Path

from tests.acceptance.support.clients import CodexConfigFileClient
from tests.acceptance.support.expectations import (
    extract_claude_description,
    extract_cline_description,
    extract_openhands_description,
    extract_roomodes_description,
)
from tests.acceptance.support.rules_source import read_directory_files
from utils.reflection.subclass_resolution import get_subclass_by_name


class AgentBuildSettings(ABC):
    @abstractmethod
    def rendered_description(self, workspace: Path) -> str: ...

    @abstractmethod
    def ignore_file_path(self, workspace: Path) -> Path: ...

    def rules_dir(self, workspace: Path) -> Path:
        raise NotImplementedError

    def role_specific_rules_dir(self, workspace: Path, slug: str) -> Path:
        raise NotImplementedError

    def generated_rules_text(self, workspace: Path) -> str:
        files = read_directory_files(self.rules_dir(workspace))
        text = "\n\n".join(files.values())
        return text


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

    def generated_rules_text(self, workspace: Path) -> str:
        text = (workspace / "AGENTS.md").read_text(encoding="utf-8")
        return text


class ZooCodeBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        content = (workspace / ".roomodes").read_text(encoding="utf-8")
        rendered = extract_roomodes_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".rooignore"
        return path

    def rules_dir(self, workspace: Path) -> Path:
        rules_dir = workspace / ".roo" / "rules"
        return rules_dir

    def role_specific_rules_dir(self, workspace: Path, slug: str) -> Path:
        rules_dir = workspace / ".roo" / f"rules-{slug}"
        return rules_dir

    def generated_rules_text(self, workspace: Path) -> str:
        roo_dir = workspace / ".roo"
        texts: list[str] = []
        for rules_dir in sorted(roo_dir.glob("rules*")):
            if rules_dir.is_dir():
                files = read_directory_files(rules_dir)
                texts.extend(files.values())
        text = "\n\n".join(texts)
        return text


class ClaudeAgentBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        agent_path = next((workspace / ".claude" / "agents").glob("*.md"))
        content = agent_path.read_text(encoding="utf-8")
        rendered = extract_claude_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".claudeignore"
        return path

    def rules_dir(self, workspace: Path) -> Path:
        rules_dir = workspace / ".claude" / "rules"
        return rules_dir


class ClineBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        skill_path = next((workspace / ".cline" / "skills").glob("*/SKILL.md"))
        content = skill_path.read_text(encoding="utf-8")
        rendered = extract_cline_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".clineignore"
        return path

    def rules_dir(self, workspace: Path) -> Path:
        rules_dir = workspace / ".cline" / "rules"
        return rules_dir


class OpenHandsBuildSettings(AgentBuildSettings):
    def rendered_description(self, workspace: Path) -> str:
        agent_path = next((workspace / ".openhands" / "agents").glob("*.md"))
        content = agent_path.read_text(encoding="utf-8")
        rendered = extract_openhands_description(content)
        return rendered

    def ignore_file_path(self, workspace: Path) -> Path:
        path = workspace / ".openhands" / "hooks.json"
        return path

    def generated_rules_text(self, workspace: Path) -> str:
        text = (workspace / "AGENTS.md").read_text(encoding="utf-8")
        return text


def get_agent_settings(builder: str) -> AgentBuildSettings:
    settings_class = get_subclass_by_name(AgentBuildSettings, f"{builder}BuildSettings")
    agent_settings = settings_class()
    return agent_settings
