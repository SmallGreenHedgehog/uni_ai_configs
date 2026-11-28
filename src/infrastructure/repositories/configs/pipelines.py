from pathlib import Path

import yaml
from pydantic import ValidationError

from application.interfaces.repositories import PipelinesRepository
from application.pipelines import PipelineValidationError
from entities import Pipeline


class YamlPipelinesRepository(PipelinesRepository):
    def __init__(self, agents_dir: Path) -> None:
        self.__pipelines_dir = agents_dir / "pipelines"

    def get_pipelines(self) -> list[Pipeline]:
        pipelines: list[Pipeline] = []
        if self.__pipelines_dir.is_dir():
            for path in sorted(self.__pipelines_dir.glob("*.yaml")):
                pipeline = self.__read_pipeline(path)
                pipelines.append(pipeline)
        return pipelines

    @staticmethod
    def __read_pipeline(path: Path) -> Pipeline:
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
            pipeline = Pipeline.model_validate(raw)
        except (yaml.YAMLError, ValidationError) as error:
            raise PipelineValidationError(f"Pipeline file '{path.name}': {error}") from error
        return pipeline
