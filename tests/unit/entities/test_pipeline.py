import pytest
from pydantic import ValidationError

from entities import (
    CallTask,
    ForkTask,
    ListenTask,
    Pipeline,
    PipelineCollection,
    PipelineStep,
    SwitchTask,
)


def build_document() -> dict:
    document = {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "feature",
        "version": "0.1.0",
        "summary": "Feature pipeline",
    }
    return document


def build_pipeline(steps: list[dict]) -> Pipeline:
    pipeline = Pipeline.model_validate({"document": build_document(), "do": steps})
    return pipeline


def call_step(name: str, then: str = "exit", agent: str = "ddd-developer") -> dict:
    step = {name: {"call": "agent", "with": {"agent": agent}, "then": then}}
    return step


def test_parses_call_task() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(),
            "do": [
                {
                    "analyze": {
                        "call": "agent",
                        "with": {"agent": "acceptance-qa-analyst", "prompt": "Analyze"},
                        "then": "exit",
                    }
                }
            ],
        }
    )

    step = pipeline.do[0]
    assert isinstance(step.task, CallTask)
    assert step.name == "analyze"
    assert step.task.with_.agent == "acceptance-qa-analyst"
    assert step.task.with_.prompt == "Analyze"


def test_parses_switch_task() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(),
            "do": [
                {
                    "decide": {
                        "switch": [{"when": "needs_info", "then": "ask_user"}],
                        "default": "exit",
                    }
                },
                {"ask_user": {"call": "agent", "with": {"agent": "ddd-developer"}, "then": "exit"}},
            ],
        }
    )

    task = pipeline.do[0].task
    assert isinstance(task, SwitchTask)
    assert task.switch[0].when == "needs_info"
    assert task.switch[0].then == "ask_user"
    assert task.default == "exit"


def test_parses_listen_task() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(),
            "do": [
                {
                    "ask_user": {
                        "listen": {"to": {"one": {"with": {"type": "human.reply"}}}},
                        "then": "exit",
                    }
                }
            ],
        }
    )

    task = pipeline.do[0].task
    assert isinstance(task, ListenTask)
    assert task.listen.to.one.with_.type == "human.reply"


def test_parses_fork_task_with_branches() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(),
            "do": [
                {
                    "checks": {
                        "fork": {
                            "compete": True,
                            "branches": [
                                {
                                    "tests": {
                                        "do": [
                                            {
                                                "run_tests": {
                                                    "call": "agent",
                                                    "with": {"agent": "ddd-developer"},
                                                }
                                            }
                                        ]
                                    }
                                }
                            ],
                        },
                        "then": "exit",
                    }
                }
            ],
        }
    )

    task = pipeline.do[0].task
    assert isinstance(task, ForkTask)
    assert task.fork.compete is True
    assert task.fork.branches[0].name == "tests"
    assert isinstance(task.fork.branches[0].do[0], PipelineStep)
    assert task.fork.branches[0].do[0].name == "run_tests"


def test_then_defaults_to_exit() -> None:
    call_step = PipelineStep.model_validate({"analyze": {"call": "agent", "with": {"agent": "ddd-developer"}}})
    listen_step = PipelineStep.model_validate(
        {"ask_user": {"listen": {"to": {"one": {"with": {"type": "human.reply"}}}}}}
    )
    fork_step = PipelineStep.model_validate(
        {"checks": {"fork": {"branches": [{"tests": {"do": [{"run": {"call": "agent", "with": {"agent": "x"}}}]}}]}}}
    )

    assert isinstance(call_step.task, CallTask)
    assert call_step.task.then == "exit"
    assert isinstance(listen_step.task, ListenTask)
    assert listen_step.task.then == "exit"
    assert isinstance(fork_step.task, ForkTask)
    assert fork_step.task.then == "exit"


def test_parses_step_named_task() -> None:
    pipeline = build_pipeline([{"task": {"call": "agent", "with": {"agent": "ddd-developer"}, "then": "exit"}}])

    step = pipeline.do[0]
    assert step.name == "task"
    assert isinstance(step.task, CallTask)
    assert step.task.with_.agent == "ddd-developer"


def test_parses_fork_branch_named_do() -> None:
    pipeline = build_pipeline(
        [
            {
                "checks": {
                    "fork": {
                        "branches": [
                            {"do": {"do": [{"run": {"call": "agent", "with": {"agent": "ddd-developer"}}}]}}
                        ]
                    },
                    "then": "exit",
                }
            }
        ]
    )

    branch = pipeline.do[0].task.fork.branches[0]
    assert branch.name == "do"
    assert branch.do[0].name == "run"


def test_rejects_unknown_construct() -> None:
    with pytest.raises(ValidationError, match="Unknown pipeline step construct"):
        Pipeline.model_validate({"document": build_document(), "do": [{"broken": {"unknown": "value"}}]})


def test_rejects_unsupported_dsl_version() -> None:
    document = build_document()
    document["dsl"] = "2.0.0"

    with pytest.raises(ValidationError, match="Unsupported pipeline dsl version"):
        Pipeline.model_validate({"document": document, "do": [{"broken": {"call": "agent", "with": {"agent": "x"}}}]})


def test_rejects_empty_steps() -> None:
    with pytest.raises(ValidationError):
        Pipeline.model_validate({"document": build_document(), "do": []})


def test_rejects_conflicting_step_constructs() -> None:
    step = {
        "both": {
            "call": "agent",
            "with": {"agent": "ddd-developer"},
            "listen": {"to": {"one": {"with": {"type": "human.reply"}}}},
        }
    }

    with pytest.raises(ValidationError, match=r"step 'both' has conflicting constructs: call, listen"):
        build_pipeline([step])


def test_rejects_unknown_fork_field() -> None:
    step = {"checks": {"fork": {"branch": []}}}

    with pytest.raises(ValidationError, match="fork.branch"):
        build_pipeline([step])


def test_rejects_non_mapping_fork_branch_body() -> None:
    step = {"checks": {"fork": {"branches": [{"tests": "run"}]}}}

    with pytest.raises(ValidationError, match=r"Fork branch 'tests' must be a mapping"):
        build_pipeline([step])


def test_rejects_invalid_pipeline_name() -> None:
    document = build_document()
    document["name"] = "Feature Pipeline"

    with pytest.raises(ValidationError, match=r"Pipeline name 'Feature Pipeline' must match pattern"):
        Pipeline.model_validate({"document": document, "do": [call_step("analyze")]})


def test_exposes_pipeline_name() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(),
            "do": [{"analyze": {"call": "agent", "with": {"agent": "ddd-developer"}}}],
        }
    )

    assert pipeline.name == "feature"


def test_rejects_duplicate_step_names() -> None:
    with pytest.raises(ValidationError, match=r"step 'analyze': duplicate step name"):
        build_pipeline([call_step("analyze"), call_step("analyze")])


def test_rejects_unknown_transition_target() -> None:
    expected = "Pipeline 'feature': step 'analyze': unknown transition target 'missing'"

    with pytest.raises(ValidationError, match=expected):
        build_pipeline([call_step("analyze", then="missing")])


def test_rejects_infinite_loop_without_exit_switch() -> None:
    with pytest.raises(ValidationError, match="cycle has no switch that leaves the loop"):
        build_pipeline(
            [
                call_step("first", then="second"),
                call_step("second", then="first"),
            ]
        )


def test_accepts_cycle_with_exit_switch() -> None:
    pipeline = build_pipeline(
        [
            call_step("first", then="decide"),
            {
                "decide": {
                    "switch": [{"when": "repeat", "then": "first"}],
                    "default": "exit",
                }
            },
        ]
    )

    assert [step.name for step in pipeline.do] == ["first", "decide"]


def test_validates_fork_branch_scope() -> None:
    with pytest.raises(ValidationError, match=r"step 'run_tests': unknown transition target 'missing'"):
        build_pipeline(
            [
                {
                    "checks": {
                        "fork": {
                            "branches": [
                                {"tests": {"do": [call_step("run_tests", then="missing")]}},
                            ]
                        },
                    }
                }
            ]
        )


def test_rejects_duplicate_names_inside_fork_branch() -> None:
    with pytest.raises(ValidationError, match=r"step 'run': duplicate step name"):
        build_pipeline(
            [
                {
                    "checks": {
                        "fork": {
                            "branches": [
                                {"tests": {"do": [call_step("run"), call_step("run")]}},
                            ]
                        },
                    }
                }
            ]
        )


@pytest.mark.parametrize("body", [[], "", None])
def test_rejects_non_mapping_fork_branch_bodies(body: object) -> None:
    step = {"checks": {"fork": {"branches": [{"tests": body}]}}}

    with pytest.raises(ValidationError, match=r"Fork branch 'tests' must be a mapping"):
        build_pipeline([step])


def test_rejects_duplicate_pipeline_names_in_collection() -> None:
    first = build_pipeline([call_step("analyze")])
    second = build_pipeline([call_step("analyze")])

    with pytest.raises(ValidationError, match=r"Pipeline 'feature': duplicate pipeline name"):
        PipelineCollection(pipelines=[first, second])


def test_accepts_unique_pipeline_names_in_collection() -> None:
    document = build_document()
    document["name"] = "quickfix"
    quickfix = Pipeline.model_validate({"document": document, "do": [call_step("analyze")]})

    collection = PipelineCollection(pipelines=[build_pipeline([call_step("analyze")]), quickfix])

    assert [pipeline.name for pipeline in collection.pipelines] == ["feature", "quickfix"]


def test_rejects_misspelled_call_prompt() -> None:
    step = {"analyze": {"call": "agent", "with": {"agent": "ddd-developer", "promt": "Analyze"}, "then": "exit"}}

    with pytest.raises(ValidationError, match="promt"):
        build_pipeline([step])


def test_rejects_misspelled_call_transition() -> None:
    step = {"analyze": {"call": "agent", "with": {"agent": "ddd-developer"}, "thn": "exit"}}

    with pytest.raises(ValidationError, match="thn"):
        build_pipeline([step])
