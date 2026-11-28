from abc import ABC, abstractmethod
from pathlib import Path

from application.config_sources import ConfigSources
from application.pipelines import PipelineMarkdownRenderer, PipelineValidator
from entities import IgnoreEntry, Pipeline, Role, Rule
from utils.filesystem.directories import replace_dir
from utils.yaml.values import quote_value_if_needed


class BaseConfigBuilder(ABC):
    def __init__(self, root_dir: Path, sources: ConfigSources, pipeline_validator: PipelineValidator) -> None:
        self._root_dir = root_dir
        self._sources = sources
        self._pipeline_validator = pipeline_validator

    def build(self) -> str:
        roles = self._sources.roles.get_roles()
        pipelines = self._sources.pipelines.get_pipelines()
        agent_names = {role.slug for role in roles}
        self._pipeline_validator.validate_pipelines(pipelines, agent_names)

        self._build_roles(roles)

        rules = self._sources.rules.get_rules()
        self._build_rules(rules)

        ignore_entries = self._sources.ignore.get_ignore_entries()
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
        header = self._pipeline_header(pipeline)
        body = PipelineMarkdownRenderer().render_body(pipeline)
        preamble = self._pipeline_preamble
        content = header + f"{preamble}\n\n{body}"
        return content

    @property
    @abstractmethod
    def _pipeline_preamble(self) -> str: ...

    def _pipeline_header(self, pipeline: Pipeline) -> str:
        description = self._pipeline_description(pipeline)
        entries = [f"description: {quote_value_if_needed(description)}"]
        header = self._render_frontmatter(entries)
        return header

    @staticmethod
    def _pipeline_description(pipeline: Pipeline) -> str:
        description = f"Run the {pipeline.name} pipeline: {pipeline.document.summary}"
        return description

    @staticmethod
    def _render_frontmatter(entries: list[str]) -> str:
        lines = ["---", *entries, "---", ""]
        frontmatter = "\n".join(lines)
        return frontmatter

    @property
    @abstractmethod
    def _success_message(self) -> str: ...
