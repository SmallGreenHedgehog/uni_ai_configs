from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from application.interfaces.repositories import PipelinesRepository, RolesRepository
from application.pipelines import PipelineValidationError
from entities import Pipeline


class YamlPipelinesRepository(PipelinesRepository):
    class DuplicateKeyFinder:
        def find(self, node: Any) -> str | None:
            duplicate = None
            pending = [node]
            while pending and duplicate is None:
                current = pending.pop()
                if isinstance(current, yaml.MappingNode):
                    duplicate = self.__mapping_duplicate(current)
                    pending.extend(value_node for _, value_node in current.value)
                elif isinstance(current, yaml.SequenceNode):
                    pending.extend(current.value)
            return duplicate

        @staticmethod
        def __mapping_duplicate(node: yaml.MappingNode) -> str | None:
            duplicate = None
            seen: list[Any] = []
            for key_node, _ in node.value:
                key = key_node.value
                if key in seen:
                    duplicate = str(key)
                    break
                seen.append(key)
            return duplicate

    def __init__(self, agents_dir: Path, roles_repository: RolesRepository) -> None:
        self.__pipelines_dir = agents_dir / "pipelines"
        self.__roles_repository = roles_repository

    def get_pipelines(self) -> list[Pipeline]:
        agent_names = {role.slug for role in self.__roles_repository.get_roles()}
        pipelines: list[Pipeline] = []
        names_by_file: dict[str, str] = {}
        for path in self.__pipeline_paths():
            pipeline = self.__read_pipeline(path)
            self.__validate_unique_name(pipeline, path, names_by_file)
            self.__validate_agents(pipeline, agent_names)
            pipelines.append(pipeline)
        return pipelines

    def __pipeline_paths(self) -> list[Path]:
        paths: list[Path] = []
        if self.__pipelines_dir.is_dir():
            candidates = [*self.__pipelines_dir.glob("*.yaml"), *self.__pipelines_dir.glob("*.yml")]
            regular_files = [path for path in candidates if path.is_file()]
            paths = sorted(regular_files, key=lambda path: path.name)
        return paths

    @classmethod
    def __read_pipeline(cls, path: Path) -> Pipeline:
        document = cls.__load_document(path)
        try:
            pipeline = Pipeline.model_validate(document)
        except ValidationError as error:
            messages = cls.__render_validation_error(document, error)
            raise PipelineValidationError(f"Pipeline file '{path.name}': {messages}") from error
        return pipeline

    @classmethod
    def __load_document(cls, path: Path) -> Any:
        try:
            content = path.read_text(encoding="utf-8")
            document = yaml.safe_load(content)
            node = yaml.compose(content)
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            raise PipelineValidationError(f"Pipeline file '{path.name}': {error}") from error
        cls.__ensure_no_duplicate_keys(path, node)
        loaded_document = document
        return loaded_document

    @classmethod
    def __ensure_no_duplicate_keys(cls, path: Path, node: Any) -> None:
        duplicate_key = cls.DuplicateKeyFinder().find(node)
        if duplicate_key is not None:
            raise PipelineValidationError(f"Pipeline file '{path.name}': duplicate key '{duplicate_key}'")

    @classmethod
    def __render_validation_error(cls, document: Any, error: ValidationError) -> str:
        value_error_prefix = "Value error, "
        rendered_messages: list[str] = []
        for details in error.errors():
            location = cls.__render_location(document, details["loc"])
            message = details["msg"].removeprefix(value_error_prefix)
            rendered = f"{location}: {message}" if location else message
            if rendered not in rendered_messages:
                rendered_messages.append(rendered)
        joined_messages = "; ".join(rendered_messages)
        return joined_messages

    @classmethod
    def __render_location(cls, document: Any, location: tuple[Any, ...]) -> str:
        segments: list[str] = []
        current = document
        for segment in location:
            if segment == "task":
                continue
            current, rendered_segment = cls.__descend(current, segment)
            segments.append(rendered_segment)
        rendered_location = ".".join(segments)
        return rendered_location

    @staticmethod
    def __descend(current: Any, segment: Any) -> tuple[Any, str]:
        if isinstance(current, dict) and segment in current:
            value = current[segment]
            rendered_segment = str(segment)
        elif isinstance(current, list) and isinstance(segment, int) and 0 <= segment < len(current):
            item = current[segment]
            is_named_mapping = isinstance(item, dict) and len(item) == 1
            if is_named_mapping:
                step_name, value = next(iter(item.items()))
                rendered_segment = step_name
            else:
                value = item
                rendered_segment = str(segment)
        else:
            value = current
            rendered_segment = str(segment)
        return value, rendered_segment

    @staticmethod
    def __validate_unique_name(pipeline: Pipeline, path: Path, names_by_file: dict[str, str]) -> None:
        existing_file = names_by_file.get(pipeline.name)
        if existing_file is not None:
            raise PipelineValidationError(
                f"Pipeline '{pipeline.name}': duplicate pipeline name in '{existing_file}' and '{path.name}'"
            )
        names_by_file[pipeline.name] = path.name

    @staticmethod
    def __validate_agents(pipeline: Pipeline, agent_names: set[str]) -> None:
        for step in pipeline.all_steps():
            agent_slug = step.agent_slug
            if agent_slug is not None and agent_slug not in agent_names:
                raise PipelineValidationError(
                    f"Pipeline '{pipeline.name}': step '{step.name}': unknown agent '{agent_slug}'"
                )
