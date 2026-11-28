from abc import ABC, abstractmethod
from pathlib import Path

from application.config_repositories import ConfigRepositories
from application.pipelines import PipelineMarkdownRenderer
from entities import IgnoreEntry, Pipeline, Role, Rule
from utils.filesystem.directories import replace_dir
from utils.yaml.values import quote_value_if_needed


class BaseConfigBuilder(ABC):
    def __init__(self, root_dir: Path, repositories: ConfigRepositories) -> None:
        self._root_dir = root_dir
        self._repositories = repositories

    def build(self) -> str:
        roles = self._repositories.roles.get_roles()
        pipelines = self._repositories.pipelines.get_pipelines()

        self._build_roles(roles)

        rules = self._repositories.rules.get_rules()
        self._build_rules(rules)

        ignore_entries = self._repositories.ignore.get_ignore_entries()
        self._build_ignore(ignore_entries)

        self._build_pipelines(pipelines)

        message = self._success_message
        return message

    @abstractmethod
    def _build_roles(self, roles: list[Role]) -> None: ...

    @abstractmethod
    def _build_rules(self, rules: list[Rule]) -> None: ...

    @abstractmethod
    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None: ...

    def _build_pipelines(self, pipelines: list[Pipeline]) -> None:
        pipelines_dir = self._pipelines_dir
        replace_dir(pipelines_dir)
        for pipeline in pipelines:
            content = self._render_pipeline(pipeline)
            (pipelines_dir / f"pipeline-{pipeline.name}.md").write_text(content, encoding="utf-8")

    @property
    @abstractmethod
    def _pipelines_dir(self) -> Path: ...

    def _render_pipeline(self, pipeline: Pipeline) -> str:
        frontmatter_entries = self._pipeline_frontmatter_entries(pipeline)
        delegation_instruction = self._pipeline_delegation_instruction
        content = PipelineMarkdownRenderer().render(pipeline, frontmatter_entries, delegation_instruction)
        return content

    @property
    @abstractmethod
    def _pipeline_delegation_instruction(self) -> str: ...

    def _pipeline_frontmatter_entries(self, pipeline: Pipeline) -> list[str]:
        description = self.__render_pipeline_description(pipeline)
        entries = [f"description: {quote_value_if_needed(description)}"]
        return entries

    @staticmethod
    def __render_pipeline_description(pipeline: Pipeline) -> str:
        description = f"Run the {pipeline.name} pipeline: {pipeline.document.summary}"
        return description

    @property
    @abstractmethod
    def _success_message(self) -> str: ...
