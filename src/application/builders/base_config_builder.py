from abc import ABC, abstractmethod
from pathlib import Path

from application.config_repositories import ConfigRepositories
from application.pipelines import PipelineMarkdownRenderer
from entities import IgnoreEntry, Pipeline, Role, Rule
from utils.yaml.values import quote_value_if_needed


class BaseConfigBuilder(ABC):
    def __init__(self, root_dir: Path, repositories: ConfigRepositories) -> None:
        self._root_dir = root_dir
        self._repositories = repositories

    def build(self) -> str:
        roles = self._repositories.roles.get_roles()
        pipelines = self._repositories.pipelines.get_pipelines()
        agent_names = self._pipeline_agent_names(roles)

        rules = self._repositories.rules.get_rules()
        ignore_entries = self._repositories.ignore.get_ignore_entries()

        self._build_roles(roles)
        self._build_rules(rules)
        self._build_ignore(ignore_entries)
        self._build_pipelines(pipelines, agent_names)

        message = self._success_message
        return message

    @abstractmethod
    def _build_roles(self, roles: list[Role]) -> None: ...

    @abstractmethod
    def _build_rules(self, rules: list[Rule]) -> None: ...

    @abstractmethod
    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None: ...

    @staticmethod
    def _pipeline_agent_names(roles: list[Role]) -> dict[str, str]:
        agent_names = {role.slug: role.slug for role in roles}
        return agent_names

    def _build_pipelines(self, pipelines: list[Pipeline], agent_names: dict[str, str]) -> None:
        pipelines_dir = self._pipelines_dir
        pipelines_dir.mkdir(parents=True, exist_ok=True)
        self.__remove_pipeline_files(pipelines_dir)
        for pipeline in pipelines:
            content = self._render_pipeline(pipeline, agent_names)
            (pipelines_dir / f"pipeline-{pipeline.name}.md").write_text(content, encoding="utf-8")

    @staticmethod
    def __remove_pipeline_files(pipelines_dir: Path) -> None:
        for path in pipelines_dir.glob("pipeline-*.md"):
            path.unlink()

    @property
    @abstractmethod
    def _pipelines_dir(self) -> Path: ...

    def _render_pipeline(self, pipeline: Pipeline, agent_names: dict[str, str]) -> str:
        frontmatter_entries = self._pipeline_frontmatter_entries(pipeline)
        delegation_instruction = self._pipeline_delegation_instruction
        renderer = PipelineMarkdownRenderer(agent_names)
        content = renderer.render(pipeline, frontmatter_entries, delegation_instruction)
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
