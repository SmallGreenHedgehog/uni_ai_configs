from pathlib import Path

import pytest
import yaml

from cli.commands.build import BuildCommand
from infrastructure.settings import settings

ROLES = {
    "roles": [
        {
            "slug": "architect",
            "name": "Architect",
            "description": "Plans the architecture",
            "roleDefinition": "You plan systems",
            "whenToUse": "When planning",
            "customInstructions": "Plan carefully",
            "groups": ["read"],
            "source": "project",
        }
    ]
}

BROKEN_PIPELINE = {
    "document": {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "broken",
        "version": "0.1.0",
        "summary": "Broken pipeline",
    },
    "do": [{"analyze": {"call": "agent", "with": {"agent": "ghost-agent"}, "then": "exit"}}],
}


def write_agents_dir(agents_dir: Path, pipeline: dict) -> None:
    agents_dir.mkdir(parents=True)
    (agents_dir / "roles.yaml").write_text(yaml.safe_dump(ROLES), encoding="utf-8")
    pipelines_dir = agents_dir / "pipelines"
    pipelines_dir.mkdir()
    (pipelines_dir / "broken.yaml").write_text(yaml.safe_dump(pipeline), encoding="utf-8")


UNSAFE_NAME_PIPELINE = {
    "document": {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "bad/name",
        "version": "0.1.0",
        "summary": "Pipeline escaping the output directory",
    },
    "do": [{"analyze": {"call": "agent", "with": {"agent": "architect"}, "then": "exit"}}],
}

BROKEN_FORK_PIPELINE = {
    "document": {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "broken",
        "version": "0.1.0",
        "summary": "Pipeline with a list-valued fork branch",
    },
    "do": [{"checks": {"fork": {"branches": [{"tests": ["run"]}]}, "then": "exit"}}],
}

FEATURE_PIPELINE = {
    "document": {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "feature",
        "version": "0.1.0",
        "summary": "Feature pipeline",
    },
    "do": [
        {
            "analyze": {
                "call": "agent",
                "with": {"agent": "architect", "prompt": "Analyze the feature"},
                "then": "exit",
            }
        }
    ],
}


def run_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pipeline: dict) -> None:
    agents_dir = tmp_path / "config" / "agents"
    write_agents_dir(agents_dir, pipeline)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(settings, "agents_dir", agents_dir)
    monkeypatch.setattr(settings, "builder", "ZooCode")
    with pytest.raises(SystemExit) as error:
        BuildCommand().run()
    assert error.value.code == 1


def test_build_command_writes_artifacts_for_injected_builder(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    agents_dir = tmp_path / "config" / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "roles.yaml").write_text(yaml.safe_dump(ROLES), encoding="utf-8")
    (agents_dir / "ignore").write_text("", encoding="utf-8")
    pipelines_dir = agents_dir / "pipelines"
    pipelines_dir.mkdir()
    (pipelines_dir / "feature.yaml").write_text(yaml.safe_dump(FEATURE_PIPELINE), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(settings, "agents_dir", agents_dir)
    monkeypatch.setattr(settings, "builder", "ZooCode")

    BuildCommand().run()

    assert (tmp_path / ".roomodes").exists()
    pipeline_file = tmp_path / ".roo" / "commands" / "pipeline-feature.md"
    assert "## Pipeline: feature" in pipeline_file.read_text(encoding="utf-8")


def test_build_reports_invalid_pipeline_and_exits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    agents_dir = tmp_path / "config" / "agents"
    write_agents_dir(agents_dir, BROKEN_PIPELINE)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(settings, "agents_dir", agents_dir)
    monkeypatch.setattr(settings, "builder", "ZooCode")

    with pytest.raises(SystemExit) as error:
        BuildCommand().run()

    assert error.value.code == 1
    assert "unknown agent 'ghost-agent'" in capsys.readouterr().out
    assert not (tmp_path / ".roomodes").exists()


def test_build_rejects_unsafe_pipeline_name(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys,
) -> None:
    run_build(tmp_path, monkeypatch, UNSAFE_NAME_PIPELINE)

    output = capsys.readouterr().out
    assert "bad/name" in output
    assert "must match pattern" in output
    assert not (tmp_path / ".roomodes").exists()
    assert not (tmp_path / ".roo").exists()


def test_build_reports_invalid_fork_branch_without_traceback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys,
) -> None:
    run_build(tmp_path, monkeypatch, BROKEN_FORK_PIPELINE)

    output = capsys.readouterr().out
    assert "Fork branch 'tests' must be a mapping" in output
    assert not (tmp_path / ".roomodes").exists()
