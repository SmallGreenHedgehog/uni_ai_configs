from pathlib import Path

import pytest

from application.pipelines import PipelineValidationError
from infrastructure.repositories import YamlPipelinesRepository

VALID_PIPELINE = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: {name}
  version: "0.1.0"
  summary: Test pipeline
do:
  - analyze:
      call: agent
      with:
        agent: ddd-developer
      then: exit
"""


def write_pipeline(pipelines_dir: Path, name: str) -> None:
    pipelines_dir.mkdir(parents=True, exist_ok=True)
    content = VALID_PIPELINE.format(name=name)
    (pipelines_dir / f"{name}.yaml").write_text(content, encoding="utf-8")


def test_returns_pipelines_sorted_by_filename(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    write_pipeline(pipelines_dir, "quickfix")
    write_pipeline(pipelines_dir, "feature")

    pipelines = YamlPipelinesRepository(tmp_path).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["feature", "quickfix"]


def test_returns_empty_list_when_directory_absent(tmp_path: Path) -> None:
    pipelines = YamlPipelinesRepository(tmp_path).get_pipelines()

    assert pipelines == []


def test_raises_on_invalid_yaml(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    (pipelines_dir / "broken.yaml").write_text("do: [unclosed\n", encoding="utf-8")

    with pytest.raises(PipelineValidationError, match="Pipeline file 'broken.yaml'"):
        YamlPipelinesRepository(tmp_path).get_pipelines()


def test_raises_on_invalid_document(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    (pipelines_dir / "broken.yaml").write_text("document: {}\n", encoding="utf-8")

    with pytest.raises(PipelineValidationError, match="Pipeline file 'broken.yaml'"):
        YamlPipelinesRepository(tmp_path).get_pipelines()
