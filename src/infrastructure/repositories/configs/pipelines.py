from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from application.interfaces.repositories import PipelinesRepository, RolesRepository
from application.pipelines import PipelineValidationError
from entities import Pipeline, PipelineCollection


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
        paths = self.__pipeline_paths()
        pipelines: list[Pipeline] = []
        for path in paths:
            pipeline = self.__read_pipeline(path)
            self.__validate_file_name(pipeline, path)
            self.__validate_agents(pipeline, agent_names)
            pipelines.append(pipeline)
        validated_pipelines = self.__validate_unique_names(pipelines, paths)
        return validated_pipelines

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
            messages = cls.__build_validation_error(document, error)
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
    def __build_validation_error(cls, document: Any, error: ValidationError) -> str:
        value_error_prefix = "Value error, "
        messages: list[str] = []
        for details in error.errors():
            location_text = cls.__build_location(document, details["loc"])
            message = details["msg"].removeprefix(value_error_prefix)
            message_text = f"{location_text}: {message}" if location_text else message
            if message_text not in messages:
                messages.append(message_text)
        joined_message = "; ".join(messages)
        return joined_message

    @classmethod
    def __build_location(cls, document: Any, location: tuple[Any, ...]) -> str:
        path_parts: list[str] = []
        node = document
        for path_part in location:
            if path_part == "task":
                continue
            node, node_name = cls.__get_next_node(node, path_part)
            path_parts.append(node_name)
        location_text = ".".join(path_parts)
        return location_text

    @staticmethod
    def __get_next_node(node: Any, path_part: Any) -> tuple[Any, str]:
        if isinstance(node, dict) and path_part in node:
            next_node = node[path_part]
            node_name = str(path_part)
        elif isinstance(node, list) and isinstance(path_part, int) and 0 <= path_part < len(node):
            item = node[path_part]
            is_named_mapping = isinstance(item, dict) and len(item) == 1
            if is_named_mapping:
                step_name, next_node = next(iter(item.items()))
                node_name = step_name
            else:
                next_node = item
                node_name = str(path_part)
        else:
            next_node = node
            node_name = str(path_part)
        return next_node, node_name

    @staticmethod
    def __validate_file_name(pipeline: Pipeline, path: Path) -> None:
        if path.stem != pipeline.name:
            raise PipelineValidationError(
                f"Pipeline file '{path.name}': name '{pipeline.name}' must match the file name '{path.stem}'"
            )

    @staticmethod
    def __validate_agents(pipeline: Pipeline, agent_names: set[str]) -> None:
        for step in pipeline.all_steps():
            agent_slug = step.agent_slug
            if agent_slug is not None and agent_slug not in agent_names:
                raise PipelineValidationError(
                    f"Pipeline '{pipeline.name}': step '{step.name}': unknown agent '{agent_slug}'"
                )

    @classmethod
    def __validate_unique_names(cls, pipelines: list[Pipeline], paths: list[Path]) -> list[Pipeline]:
        try:
            collection = PipelineCollection(pipelines=pipelines)
        except ValidationError as error:
            raise cls.__build_duplicate_name_error(error, paths) from error
        validated_pipelines = collection.pipelines
        return validated_pipelines

    @classmethod
    def __build_duplicate_name_error(cls, error: ValidationError, paths: list[Path]) -> PipelineValidationError:
        details = error.errors()[0]
        index = int(details["loc"][1])
        path = paths[index]
        name = details["ctx"]["name"]
        message = f"Pipeline file '{path.name}': duplicate pipeline name '{name}'"
        duplicate_error = PipelineValidationError(message)
        return duplicate_error
