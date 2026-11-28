import shutil
from pathlib import Path

import pytest
import yaml

from application.builders import ClaudeAgentBuilder, CodexBuilder, OpenHandsBuilder, ZooCodeBuilder
from application.config_repositories import ConfigRepositories, TemplateRepositories
from application.initializers import ConfigInitializer
from application.pipelines import PipelineValidationError
from entities import Pipeline
from infrastructure.repositories import (
    MarkdownRulesRepository,
    PackageIgnoreTemplateRepository,
    PackagePipelinesTemplateRepository,
    PackageRolesTemplateRepository,
    PackageRulesTemplateRepository,
    TextIgnoreRepository,
    YamlPipelinesRepository,
    YamlRolesRepository,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]

BUILDERS = [
    (OpenHandsBuilder, ".openhands/skills", True),
    (ClaudeAgentBuilder, ".claude/commands", True),
    (CodexBuilder, ".codex/prompts", False),
    (ZooCodeBuilder, ".roo/commands", True),
]

AGENT_NAMES = {
    OpenHandsBuilder: "acceptance-qa-analyst",
    ClaudeAgentBuilder: "03-acceptance-qa-analyst",
    CodexBuilder: "acceptance-qa-analyst",
    ZooCodeBuilder: "acceptance-qa-analyst",
}


def create_repositories(agents_dir: Path) -> ConfigRepositories:
    roles_repository = YamlRolesRepository(agents_dir)
    repositories = ConfigRepositories(
        roles=roles_repository,
        rules=MarkdownRulesRepository(agents_dir),
        ignore=TextIgnoreRepository(agents_dir),
        pipelines=YamlPipelinesRepository(agents_dir, roles_repository),
    )
    return repositories


class FailsOnSecondPipelineBuilder(ZooCodeBuilder):
    def __init__(self, root_dir: Path, repositories: ConfigRepositories) -> None:
        super().__init__(root_dir=root_dir, repositories=repositories)
        self.__render_attempts = 0

    def _render_pipeline(self, pipeline: Pipeline, agent_names: dict[str, str]) -> str:
        self.__render_attempts += 1
        if self.__render_attempts == 2:
            raise RuntimeError("pipeline rendering failed")
        content = super()._render_pipeline(pipeline, agent_names)
        return content


def create_template_repositories() -> TemplateRepositories:
    repositories = TemplateRepositories(
        roles=PackageRolesTemplateRepository(),
        rules=PackageRulesTemplateRepository(),
        ignore=PackageIgnoreTemplateRepository(),
        pipelines=PackagePipelinesTemplateRepository(),
    )
    return repositories


@pytest.mark.parametrize(("builder_class", "output_dir", "has_frontmatter"), BUILDERS)
def test_builds_scaffolded_pipelines_for_every_builder(
    tmp_path: Path, builder_class: type, output_dir: str, has_frontmatter: bool
) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, repositories=create_template_repositories()).initialize()
    builder = builder_class(
        root_dir=tmp_path,
        repositories=create_repositories(agents_dir),
    )

    builder.build()

    pipelines_dir = tmp_path / output_dir
    pipeline_files = sorted(path.name for path in pipelines_dir.glob("pipeline-*.md"))
    assert pipeline_files == ["pipeline-bugfix.md", "pipeline-feature.md", "pipeline-refactoring.md"]
    feature_content = (pipelines_dir / "pipeline-feature.md").read_text(encoding="utf-8")
    assert feature_content.startswith("---") is has_frontmatter
    assert "tools:" not in feature_content
    assert "## Pipeline: feature" in feature_content
    assert f"- Agent: {AGENT_NAMES[builder_class]}" in feature_content
    assert "- Branch: tests" in feature_content
    assert "- Wait for one message of type: human.reply" in feature_content


@pytest.mark.parametrize(("builder_class", "output_dir", "has_frontmatter"), BUILDERS)
def test_builds_pipelines_from_repository_templates(
    tmp_path: Path, builder_class: type, output_dir: str, has_frontmatter: bool
) -> None:
    templates_dir = REPOSITORY_ROOT / "src" / "templates"
    builder = builder_class(
        root_dir=tmp_path,
        repositories=create_repositories(templates_dir),
    )

    builder.build()

    refactoring_content = (tmp_path / output_dir / "pipeline-refactoring.md").read_text(encoding="utf-8")
    assert refactoring_content.startswith("---") is has_frontmatter
    assert "## Pipeline: refactoring" in refactoring_content
    assert "- Type: fork" in refactoring_content


def test_rejects_pipeline_with_unknown_agent(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, repositories=create_template_repositories()).initialize()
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
        agent: ghost-agent
      then: exit
"""
    (agents_dir / "pipelines" / "broken.yaml").write_text(broken_pipeline, encoding="utf-8")
    builder = ZooCodeBuilder(
        root_dir=tmp_path,
        repositories=create_repositories(agents_dir),
    )

    with pytest.raises(PipelineValidationError, match="unknown agent 'ghost-agent'"):
        builder.build()

    assert not (tmp_path / ".roo").exists()


def test_keeps_user_commands_and_removes_stale_pipelines(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, repositories=create_template_repositories()).initialize()
    commands_dir = tmp_path / ".roo" / "commands"
    commands_dir.mkdir(parents=True)
    user_command = commands_dir / "my-command.md"
    user_command.write_text("user command\n", encoding="utf-8")
    stale_pipeline = commands_dir / "pipeline-stale.md"
    stale_pipeline.write_text("stale pipeline\n", encoding="utf-8")
    builder = ZooCodeBuilder(
        root_dir=tmp_path,
        repositories=create_repositories(agents_dir),
    )

    builder.build()

    assert user_command.read_text(encoding="utf-8") == "user command\n"
    assert not stale_pipeline.exists()
    assert (commands_dir / "pipeline-feature.md").exists()
    assert not list(commands_dir.glob("*.tmp"))


def test_keeps_existing_artifacts_when_rendering_fails(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, repositories=create_template_repositories()).initialize()
    commands_dir = tmp_path / ".roo" / "commands"
    commands_dir.mkdir(parents=True)
    existing_pipeline = commands_dir / "pipeline-feature.md"
    existing_pipeline.write_text("old pipeline\n", encoding="utf-8")
    stale_pipeline = commands_dir / "pipeline-stale.md"
    stale_pipeline.write_text("stale pipeline\n", encoding="utf-8")
    builder = FailsOnSecondPipelineBuilder(
        root_dir=tmp_path,
        repositories=create_repositories(agents_dir),
    )

    with pytest.raises(RuntimeError, match="pipeline rendering failed"):
        builder.build()

    assert existing_pipeline.read_text(encoding="utf-8") == "old pipeline\n"
    assert stale_pipeline.read_text(encoding="utf-8") == "stale pipeline\n"
    assert not list(commands_dir.glob("*.tmp"))


def test_keeps_user_commands_when_no_pipelines_configured(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    initializer = ConfigInitializer(agents_dir=agents_dir, repositories=create_template_repositories())
    initializer.initialize()
    shutil.rmtree(agents_dir / "pipelines")
    commands_dir = tmp_path / ".claude" / "commands"
    commands_dir.mkdir(parents=True)
    user_command = commands_dir / "my-command.md"
    user_command.write_text("user command\n", encoding="utf-8")
    builder = ClaudeAgentBuilder(
        root_dir=tmp_path,
        repositories=create_repositories(agents_dir),
    )

    builder.build()

    assert user_command.read_text(encoding="utf-8") == "user command\n"
    assert not list(commands_dir.glob("pipeline-*.md"))


def test_keeps_multiline_frontmatter_on_a_single_line(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, repositories=create_template_repositories()).initialize()
    multiline_pipeline = """
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: multiline
  version: "0.1.0"
  summary: |-
    Feature
    name: evil
do:
  - analyze:
      call: agent
      with:
        agent: ddd-developer
      then: exit
"""
    (agents_dir / "pipelines" / "multiline.yaml").write_text(multiline_pipeline, encoding="utf-8")
    builder = ZooCodeBuilder(
        root_dir=tmp_path,
        repositories=create_repositories(agents_dir),
    )

    builder.build()

    content = (tmp_path / ".roo" / "commands" / "pipeline-multiline.md").read_text(encoding="utf-8")
    lines = content.splitlines()
    assert lines.count("---") == 2
    assert sum(1 for line in lines if line.startswith("description:")) == 1
    assert not any(line == "name: evil" for line in lines)
    frontmatter = yaml.safe_load(content.split("---")[1])
    assert frontmatter["description"] == "Run the multiline pipeline: Feature\nname: evil"
