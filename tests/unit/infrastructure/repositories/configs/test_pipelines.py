from pathlib import Path

import pytest

from application.interfaces.repositories import RolesRepository
from application.pipelines import PipelineValidationError
from entities import Role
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
        agent: {agent}
      then: exit
"""


class InMemoryRolesRepository(RolesRepository):
    def __init__(self, slugs: list[str]) -> None:
        self.__slugs = slugs

    def get_roles(self) -> list[Role]:
        roles = [
            Role(
                slug=slug,
                name=slug,
                description=slug,
                role_definition=slug,
                when_to_use=slug,
                custom_instructions=slug,
                groups=[],
                source="project",
            )
            for slug in self.__slugs
        ]
        return roles


def write_pipeline(pipelines_dir: Path, name: str, agent: str = "ddd-developer", suffix: str = ".yaml") -> None:
    pipelines_dir.mkdir(parents=True, exist_ok=True)
    content = VALID_PIPELINE.format(name=name, agent=agent)
    (pipelines_dir / f"{name}{suffix}").write_text(content, encoding="utf-8")


def create_repository(tmp_path: Path, slugs: list[str] | None = None) -> YamlPipelinesRepository:
    roles_repository = InMemoryRolesRepository(slugs if slugs is not None else ["ddd-developer"])
    repository = YamlPipelinesRepository(tmp_path, roles_repository)
    return repository


def test_returns_pipelines_sorted_by_filename(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    write_pipeline(pipelines_dir, "quickfix")
    write_pipeline(pipelines_dir, "feature")

    pipelines = create_repository(tmp_path).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["feature", "quickfix"]


def test_returns_empty_list_when_directory_absent(tmp_path: Path) -> None:
    pipelines = create_repository(tmp_path).get_pipelines()

    assert pipelines == []


def test_raises_on_invalid_yaml(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    (pipelines_dir / "broken.yaml").write_text("do: [unclosed\n", encoding="utf-8")

    with pytest.raises(PipelineValidationError, match="Pipeline file 'broken.yaml'"):
        create_repository(tmp_path).get_pipelines()


def test_raises_on_invalid_document(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    (pipelines_dir / "broken.yaml").write_text("document: {}\n", encoding="utf-8")

    with pytest.raises(PipelineValidationError, match="Pipeline file 'broken.yaml'"):
        create_repository(tmp_path).get_pipelines()


def test_accepts_pipeline_with_known_agent(tmp_path: Path) -> None:
    write_pipeline(tmp_path / "pipelines", "feature")

    pipelines = create_repository(tmp_path, slugs=["ddd-developer"]).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["feature"]


def test_rejects_duplicate_pipeline_names(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    write_pipeline(pipelines_dir, "feature", suffix=".yaml")
    write_pipeline(pipelines_dir, "feature", suffix=".yml")

    with pytest.raises(PipelineValidationError, match="Pipeline file 'feature.yml': duplicate pipeline name 'feature'"):
        create_repository(tmp_path).get_pipelines()


def test_rejects_pipeline_when_file_name_does_not_match(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    content = VALID_PIPELINE.format(name="other", agent="ddd-developer")
    (pipelines_dir / "feature.yaml").write_text(content, encoding="utf-8")
    expected = "Pipeline file 'feature.yaml': name 'other' must match the file name 'feature'"

    with pytest.raises(PipelineValidationError, match=expected):
        create_repository(tmp_path).get_pipelines()


def test_accepts_pipeline_when_file_name_matches(tmp_path: Path) -> None:
    write_pipeline(tmp_path / "pipelines", "feature")

    pipelines = create_repository(tmp_path).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["feature"]


def test_reports_missing_call_with_location(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    broken_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Broken pipeline
do:
  - bind:
      call: agent
      then: exit
"""
    (pipelines_dir / "broken.yaml").write_text(broken_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match=r"do\.bind\.with"):
        create_repository(tmp_path).get_pipelines()


def test_reports_unknown_call_field_location(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    broken_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Broken pipeline
do:
  - bind:
      call: agent
      with:
        agent: ddd-developer
        teammate: reviewer
      then: exit
"""
    (pipelines_dir / "broken.yaml").write_text(broken_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match=r"do\.bind\.with\.teammate"):
        create_repository(tmp_path).get_pipelines()


def test_rejects_pipeline_with_unknown_agent(tmp_path: Path) -> None:
    write_pipeline(tmp_path / "pipelines", "feature", agent="ghost-agent")

    with pytest.raises(
        PipelineValidationError, match="Pipeline 'feature': step 'analyze': unknown agent 'ghost-agent'"
    ):
        create_repository(tmp_path, slugs=["ddd-developer"]).get_pipelines()


def test_reports_misspelled_call_prompt_location(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    broken_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Broken pipeline
do:
  - analyze:
      call: agent
      with:
        agent: ddd-developer
        promt: Analyze
      then: exit
"""
    (pipelines_dir / "broken.yaml").write_text(broken_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match=r"do\.analyze\.with\.promt"):
        create_repository(tmp_path).get_pipelines()


def test_reports_misspelled_call_transition_location(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    broken_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Broken pipeline
do:
  - analyze:
      call: agent
      with:
        agent: ddd-developer
      thn: exit
"""
    (pipelines_dir / "broken.yaml").write_text(broken_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match=r"do\.analyze\.thn"):
        create_repository(tmp_path).get_pipelines()


@pytest.mark.parametrize("branch_body", ["run", '""', "[]", "null"])
def test_reports_non_mapping_fork_branch_body(tmp_path: Path, branch_body: str) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    broken_pipeline = f"""
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Broken pipeline
do:
  - checks:
      fork:
        branches:
          - tests: {branch_body}
"""
    (pipelines_dir / "broken.yaml").write_text(broken_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match="Fork branch 'tests' must be a mapping"):
        create_repository(tmp_path).get_pipelines()


def test_reads_yml_pipeline(tmp_path: Path) -> None:
    write_pipeline(tmp_path / "pipelines", "feature", suffix=".yml")

    pipelines = create_repository(tmp_path).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["feature"]


def test_sorts_mixed_extension_pipelines_by_file_name(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    write_pipeline(pipelines_dir, "zeta", suffix=".yml")
    write_pipeline(pipelines_dir, "alpha")
    write_pipeline(pipelines_dir, "middle", suffix=".yml")

    pipelines = create_repository(tmp_path).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["alpha", "middle", "zeta"]


def test_rejects_duplicate_document_key(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    duplicated_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: First document
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Second document
do:
  - analyze:
      call: agent
      with:
        agent: ddd-developer
      then: exit
"""
    (pipelines_dir / "broken.yaml").write_text(duplicated_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match=r"Pipeline file 'broken\.yaml': duplicate key 'document'"):
        create_repository(tmp_path).get_pipelines()


def test_rejects_duplicate_key_inside_step(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    duplicated_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: broken
  version: "0.1.0"
  summary: Broken pipeline
do:
  - analyze:
      call: agent
      with:
        agent: ddd-developer
      then: exit
      then: exit
"""
    (pipelines_dir / "broken.yaml").write_text(duplicated_pipeline, encoding="utf-8")

    with pytest.raises(PipelineValidationError, match=r"Pipeline file 'broken\.yaml': duplicate key 'then'"):
        create_repository(tmp_path).get_pipelines()


def test_reports_invalid_utf8_file(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    pipelines_dir.mkdir(parents=True)
    (pipelines_dir / "broken.yaml").write_bytes(b"document: \xff\xfe\n")

    with pytest.raises(PipelineValidationError, match="Pipeline file 'broken.yaml'"):
        create_repository(tmp_path).get_pipelines()


def test_ignores_directory_named_like_pipeline(tmp_path: Path) -> None:
    pipelines_dir = tmp_path / "pipelines"
    (pipelines_dir / "dir.yaml").mkdir(parents=True)
    write_pipeline(pipelines_dir, "feature")

    pipelines = create_repository(tmp_path).get_pipelines()

    assert [pipeline.name for pipeline in pipelines] == ["feature"]
