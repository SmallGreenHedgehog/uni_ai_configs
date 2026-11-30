import re

import pytest
from pytest_bdd import given, parsers, then, when

from infrastructure.settings import settings
from tests.acceptance.support.context import ScenarioState

BUILDER_CONFIG_LABELS = {
    "ZooCode": "Zoo Code",
    "Codex": "Codex",
    "ClaudeAgent": "Claude Agent",
    "OpenHands": "OpenHands",
}

UNKNOWN_AGENT_PIPELINE = {
    "document": {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "broken",
        "version": "0.1.0",
        "summary": "Pipeline with an unknown agent",
    },
    "do": [
        {
            "analyze": {
                "call": "agent",
                "with": {"agent": "ghost-agent"},
                "then": "exit",
            }
        }
    ],
}


@given(parsers.parse("выбран сборщик {builder}"))
def builder_selected(builder: str) -> None:
    settings.builder = builder


@given(parsers.parse("в каталоге конфигурации агентов существует пайплайн {name}"))
def pipeline_exists(name: str, default_pipeline_documents: list[dict], yaml_file_client) -> None:
    document = next(
        document
        for document in default_pipeline_documents
        if document["document"]["name"] == name
    )
    yaml_file_client.write(settings.agents_dir / "pipelines" / f"{name}.yaml", document)


@given("в каталоге конфигурации агентов существует пайплайн с неизвестным агентом")
def pipeline_with_unknown_agent_exists(yaml_file_client) -> None:
    yaml_file_client.write(settings.agents_dir / "pipelines" / "broken.yaml", UNKNOWN_AGENT_PIPELINE)


@when("сборка конфигурации с пайплайнами выполнена")
def build_with_pipelines_executed(build_client, scenario_state: ScenarioState) -> None:
    scenario_state.command_output = build_client.run()


@when("сборка конфигурации с пайплайнами завершается с ошибкой")
def build_with_pipelines_fails(build_client) -> None:
    with pytest.raises(SystemExit) as error:
        build_client.run()
    assert error.value.code == 1


@then(parsers.parse("пайплайн feature собран в файл {path}"))
def feature_pipeline_written(workspace, scenario_state: ScenarioState, path: str) -> None:
    scenario_state.pipeline_path = path
    assert (workspace / path).exists()


@then("собранный пайплайн содержит заголовок feature")
def built_pipeline_has_heading(workspace, scenario_state: ScenarioState) -> None:
    content = (workspace / scenario_state.pipeline_path).read_text(encoding="utf-8")
    assert "## Pipeline: feature" in content


@then("собранный пайплайн содержит делегирование агенту architect")
def built_pipeline_has_agent(workspace, scenario_state: ScenarioState) -> None:
    content = (workspace / scenario_state.pipeline_path).read_text(encoding="utf-8")
    assert re.search(r"- Agent: (?:\d{2}-)?architect\b", content)


@then("собранный пайплайн содержит ветку fork tests")
def built_pipeline_has_fork_branch(workspace, scenario_state: ScenarioState) -> None:
    content = (workspace / scenario_state.pipeline_path).read_text(encoding="utf-8")
    assert "- Branch: tests" in content


@then("собранный пайплайн содержит остановку на сообщение human.reply")
def built_pipeline_has_listen(workspace, scenario_state: ScenarioState) -> None:
    content = (workspace / scenario_state.pipeline_path).read_text(encoding="utf-8")
    assert "- Wait for one message of type: human.reply" in content


@then(parsers.parse("вывод команды сообщает, что конфигурация {builder} собрана"))
def build_success_reported(scenario_state: ScenarioState, builder: str) -> None:
    label = BUILDER_CONFIG_LABELS[builder]
    assert f"Built {label} config" in scenario_state.command_output


@then("нативные файлы конфигурации отсутствуют")
def native_outputs_absent(workspace) -> None:
    assert not (workspace / ".roo").exists()
