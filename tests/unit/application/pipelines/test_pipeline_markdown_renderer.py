from application.pipelines import PipelineMarkdownRenderer
from entities import Pipeline


def build_pipeline() -> Pipeline:
    document = {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "feature",
        "version": "0.1.0",
        "summary": "Feature pipeline",
    }
    steps = [
        {
            "analyze": {
                "call": "agent",
                "with": {"agent": "acceptance-qa-analyst", "prompt": "Analyze requirements"},
                "then": "decide",
            }
        },
        {
            "decide": {
                "switch": [{"when": "needs_info", "then": "ask_user"}],
                "default": "implement",
            }
        },
        {
            "ask_user": {
                "listen": {"to": {"one": {"with": {"type": "human.reply"}}}},
                "then": "analyze",
            }
        },
        {
            "implement": {
                "fork": {
                    "branches": [
                        {"tests": {"do": [{"run_tests": {"call": "agent", "with": {"agent": "ddd-developer"}}}]}},
                        {"quality": {"do": [{"run_quality": {"call": "agent", "with": {"agent": "ddd-developer"}}}]}},
                    ]
                },
                "then": "exit",
            }
        },
    ]
    pipeline = Pipeline.model_validate({"document": document, "do": steps})
    return pipeline


def test_render_body_includes_document_metadata() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "## Pipeline: feature" in body
    assert "- dsl: 1.0.0" in body
    assert "- summary: Feature pipeline" in body


def test_render_body_includes_call_agent_and_prompt() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "- Type: call" in body
    assert "- Agent: acceptance-qa-analyst" in body
    assert "- Prompt: Analyze requirements" in body


def test_render_body_includes_switch_conditions() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "- When needs_info: then ask_user" in body
    assert "- Default: implement" in body


def test_render_body_includes_loop_back_transition() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "#### Step 3: ask_user" in body
    assert "- Then: analyze" in body


def test_render_body_includes_listen_stop_instruction() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "- Type: listen" in body
    assert "- Wait for one message of type: human.reply" in body


def test_render_body_includes_all_fork_branches() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "- Type: fork" in body
    assert "- Branch: tests" in body
    assert "- Branch: quality" in body


def test_render_body_includes_nested_branch_steps() -> None:
    body = PipelineMarkdownRenderer().render_body(build_pipeline())

    assert "##### Step 4.1.1: run_tests" in body
    assert "##### Step 4.2.1: run_quality" in body
