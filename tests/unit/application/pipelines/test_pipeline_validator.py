import pytest
from pydantic import ValidationError

from application.pipelines import PipelineValidationError, PipelineValidator
from entities import Pipeline, PipelineDocument


def build_pipeline(steps: list[dict], name: str = "feature") -> Pipeline:
    document = {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": name,
        "version": "0.1.0",
        "summary": "Feature pipeline",
    }
    pipeline = Pipeline.model_validate({"document": document, "do": steps})
    return pipeline


def call_step(name: str, then: str = "exit", agent: str = "ddd-developer") -> dict:
    step = {name: {"call": "agent", "with": {"agent": agent}, "then": then}}
    return step


def test_accepts_valid_pipeline() -> None:
    pipeline = build_pipeline(
        [
            call_step("analyze", then="implement"),
            call_step("implement", then="exit"),
        ]
    )

    PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_rejects_unknown_transition_target() -> None:
    pipeline = build_pipeline([call_step("analyze", then="missing")])

    expected = "Pipeline 'feature': step 'analyze': unknown transition target 'missing'"
    with pytest.raises(PipelineValidationError, match=expected):
        PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_rejects_unknown_agent() -> None:
    pipeline = build_pipeline([call_step("analyze", agent="unknown-agent")])

    expected = "Pipeline 'feature': step 'analyze': unknown agent 'unknown-agent'"
    with pytest.raises(PipelineValidationError, match=expected):
        PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_rejects_empty_steps() -> None:
    document = PipelineDocument(dsl="1.0.0", namespace="uni-ai", name="feature", version="0.1.0", summary="summary")
    pipeline = Pipeline.model_construct(document=document, do=[])

    with pytest.raises(PipelineValidationError, match="'do' must not be empty"):
        PipelineValidator().validate_pipelines([pipeline], set())


def test_rejects_duplicate_step_names() -> None:
    pipeline = build_pipeline([call_step("analyze"), call_step("analyze")])

    with pytest.raises(PipelineValidationError, match=r"step 'analyze': duplicate step name"):
        PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_rejects_infinite_loop_without_exit_switch() -> None:
    pipeline = build_pipeline(
        [
            call_step("first", then="second"),
            call_step("second", then="first"),
        ]
    )

    with pytest.raises(PipelineValidationError, match="cycle has no switch that leaves the loop"):
        PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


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

    PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_validates_fork_branch_scope() -> None:
    pipeline = build_pipeline(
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

    with pytest.raises(PipelineValidationError, match=r"step 'run_tests': unknown transition target 'missing'"):
        PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_rejects_duplicate_names_inside_fork_branch() -> None:
    pipeline = build_pipeline(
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

    with pytest.raises(PipelineValidationError, match=r"step 'run': duplicate step name"):
        PipelineValidator().validate_pipelines([pipeline], {"ddd-developer"})


def test_rejects_malformed_document_before_validation() -> None:
    with pytest.raises(ValidationError):
        build_pipeline([{"broken": {"call": "agent"}}])
