from pathlib import Path

from application.config_repositories import TemplateRepositories
from entities import AgentConfigTemplate


class ConfigInitializer:
    def __init__(self, agents_dir: Path, repositories: TemplateRepositories) -> None:
        self.__agents_dir = agents_dir
        self.__repositories = repositories

    def initialize(self) -> tuple[list[Path], list[Path]]:
        templates = self.__collect_templates()
        created_files: list[Path] = []
        skipped_files: list[Path] = []
        for template in templates:
            target_path = self.__agents_dir / template.relative_path
            if target_path.exists():
                skipped_files.append(target_path)
            else:
                self.__write_template(target_path, template.content)
                created_files.append(target_path)
        return created_files, skipped_files

    def __collect_templates(self) -> list[AgentConfigTemplate]:
        templates = []
        templates.extend(self.__repositories.roles.get_role_templates())
        templates.extend(self.__repositories.rules.get_rule_templates())
        templates.extend(self.__repositories.ignore.get_ignore_templates())
        templates.extend(self.__repositories.pipelines.get_pipeline_templates())
        return templates

    @staticmethod
    def __write_template(target_path: Path, content: str) -> None:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(content, encoding="utf-8")
