from abc import ABC, abstractmethod
from pathlib import Path

from tests.acceptance.bindings.common.support.rules_source import read_directory_files
from utils.reflection.subclass_resolution import get_subclass_by_name


class AgentBuildSettings(ABC):
    @abstractmethod
    def rendered_description(self, workspace: Path) -> str: ...

    @abstractmethod
    def ignore_file_path(self, workspace: Path) -> Path: ...

    @abstractmethod
    def remove_outputs(self, workspace: Path) -> None: ...

    def rules_dir(self, workspace: Path) -> Path:
        raise NotImplementedError

    def skills_dir(self, workspace: Path) -> Path:
        raise NotImplementedError

    def role_specific_rules_dir(self, workspace: Path, slug: str) -> Path:
        raise NotImplementedError

    def generated_rules_text(self, workspace: Path) -> str:
        files = read_directory_files(self.rules_dir(workspace))
        text = "\n\n".join(files.values())
        return text


def get_agent_settings(builder: str) -> AgentBuildSettings:
    settings_class = get_subclass_by_name(AgentBuildSettings, f"{builder}BuildSettings")
    agent_settings = settings_class()
    return agent_settings
