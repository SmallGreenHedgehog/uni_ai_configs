from pathlib import Path

import yaml
from pydantic import ValidationError

from application.interfaces.repositories import PipelinesRepository, RolesRepository
from application.pipelines import PipelineValidationError
from entities import Pipeline


class YamlPipelinesRepository(PipelinesRepository):
    def __init__(self, agents_dir: Path, roles_repository: RolesRepository) -> None:
        self.__pipelines_dir = agents_dir / "pipelines"
        self.__roles_repository = roles_repository

    def get_pipelines(self) -> list[Pipeline]:
        agent_names = {role.slug for role in self.__roles_repository.get_roles()}
        pipelines: list[Pipeline] = []
        if self.__pipelines_dir.is_dir():
            for path in sorted(self.__pipelines_dir.glob("*.yaml")):
                pipeline = self.__read_pipeline(path)
                self.__validate_agents(pipeline, agent_names)
                pipelines.append(pipeline)
        return pipelines

    @staticmethod
    def __read_pipeline(path: Path) -> Pipeline:
        value_error_prefix = "Value error, "
        try:
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            raise PipelineValidationError(f"Pipeline file '{path.name}': {error}") from error
        try:
            pipeline = Pipeline.model_validate(document)
        except ValidationError as error:
            raw_messages = [details["msg"] for details in error.errors()]
            messages = [message.removeprefix(value_error_prefix) for message in raw_messages]
            joined_messages = "; ".join(messages)
            raise PipelineValidationError(f"Pipeline file '{path.name}': {joined_messages}") from error
        return pipeline

    @staticmethod
    def __validate_agents(pipeline: Pipeline, agent_names: set[str]) -> None:
        for step in pipeline.all_steps():
            agent_slug = step.agent_slug
            if agent_slug is not None and agent_slug not in agent_names:
                raise PipelineValidationError(
                    f"Pipeline '{pipeline.name}': step '{step.name}': unknown agent '{agent_slug}'"
                )
