from pathlib import Path

import pytest

from application.builders import ClaudeAgentBuilder, CodexBuilder, OpenHandsBuilder, ZooCodeBuilder
from application.config_sources import ConfigSources, TemplateSources
from application.initializers import ConfigInitializer
from application.pipelines import PipelineValidationError, PipelineValidator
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


def create_config_sources(agents_dir: Path) -> ConfigSources:
    sources = ConfigSources(
        roles=YamlRolesRepository(agents_dir),
        rules=MarkdownRulesRepository(agents_dir),
        ignore=TextIgnoreRepository(agents_dir),
        pipelines=YamlPipelinesRepository(agents_dir),
    )
    return sources


def create_template_sources() -> TemplateSources:
    sources = TemplateSources(
        roles=PackageRolesTemplateRepository(),
        rules=PackageRulesTemplateRepository(),
        ignore=PackageIgnoreTemplateRepository(),
        pipelines=PackagePipelinesTemplateRepository(),
    )
    return sources


@pytest.mark.parametrize(("builder_class", "output_dir", "has_frontmatter"), BUILDERS)
def test_builds_scaffolded_pipelines_for_every_builder(
    tmp_path: Path, builder_class: type, output_dir: str, has_frontmatter: bool
) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, sources=create_template_sources()).initialize()
    builder = builder_class(
        root_dir=tmp_path,
        sources=create_config_sources(agents_dir),
        pipeline_validator=PipelineValidator(),
    )

    builder.build()

    pipelines_dir = tmp_path / output_dir
    pipeline_files = sorted(path.name for path in pipelines_dir.glob("pipeline-*.md"))
    assert pipeline_files == ["pipeline-bugfix.md", "pipeline-feature.md", "pipeline-refactoring.md"]
    feature_content = (pipelines_dir / "pipeline-feature.md").read_text(encoding="utf-8")
    assert feature_content.startswith("---") is has_frontmatter
    assert "tools:" not in feature_content
    assert "## Pipeline: feature" in feature_content
    assert "- Agent: acceptance-qa-analyst" in feature_content
    assert "- Branch: tests" in feature_content
    assert "- Wait for one message of type: human.reply" in feature_content


@pytest.mark.parametrize(("builder_class", "output_dir", "has_frontmatter"), BUILDERS)
def test_builds_pipelines_from_repository_templates(
    tmp_path: Path, builder_class: type, output_dir: str, has_frontmatter: bool
) -> None:
    templates_dir = REPOSITORY_ROOT / "src" / "templates"
    builder = builder_class(
        root_dir=tmp_path,
        sources=create_config_sources(templates_dir),
        pipeline_validator=PipelineValidator(),
    )

    builder.build()

    refactoring_content = (tmp_path / output_dir / "pipeline-refactoring.md").read_text(encoding="utf-8")
    assert refactoring_content.startswith("---") is has_frontmatter
    assert "## Pipeline: refactoring" in refactoring_content
    assert "- Type: fork" in refactoring_content


def test_rejects_pipeline_with_unknown_agent(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    ConfigInitializer(agents_dir=agents_dir, sources=create_template_sources()).initialize()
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
        sources=create_config_sources(agents_dir),
        pipeline_validator=PipelineValidator(),
    )

    with pytest.raises(PipelineValidationError, match="unknown agent 'ghost-agent'"):
        builder.build()

    assert not (tmp_path / ".roo").exists()
