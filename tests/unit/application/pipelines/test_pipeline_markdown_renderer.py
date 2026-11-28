from application.pipelines import PipelineMarkdownRenderer, PipelineStepMarkdownRenderer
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


def render_document(entries: list[str] | None = None) -> str:
    content = PipelineMarkdownRenderer().render(
        build_pipeline(),
        entries if entries is not None else ["description: Feature pipeline"],
        "Delegate each step to the matching sub-agent.",
    )
    return content


def build_competing_pipeline() -> Pipeline:
    document = {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "bugfix",
        "version": "0.1.0",
        "summary": "Bugfix pipeline",
    }
    steps = [
        {
            "checks": {
                "fork": {
                    "compete": True,
                    "branches": [
                        {"tests": {"do": [{"run_tests": {"call": "agent", "with": {"agent": "ddd-developer"}}}]}},
                        {"quality": {"do": [{"run_quality": {"call": "agent", "with": {"agent": "ddd-developer"}}}]}},
                    ],
                },
                "then": "exit",
            }
        }
    ]
    pipeline = Pipeline.model_validate({"document": document, "do": steps})
    return pipeline


def test_renders_frontmatter_when_entries_given() -> None:
    content = render_document(["name: pipeline-feature", "description: Feature pipeline"])

    assert content.startswith("---\n")
    assert "name: pipeline-feature" in content
    assert "\n---\n\n" in content


def test_omits_frontmatter_when_entries_empty() -> None:
    content = render_document([])

    assert not content.startswith("---")
    assert content.startswith("Delegate each step to the matching sub-agent.")


def test_places_delegation_instruction_before_body() -> None:
    content = render_document()

    instruction_index = content.index("Delegate each step to the matching sub-agent.")
    heading_index = content.index("## Pipeline: feature")
    assert instruction_index < heading_index


def test_renders_document_metadata() -> None:
    content = render_document()

    assert "## Pipeline: feature" in content
    assert "- dsl: 1.0.0" in content
    assert "- summary: Feature pipeline" in content
    assert "### Execution rules" in content
    assert "### Steps" in content
    assert content.endswith("\n")
    assert not content.endswith("\n\n")


def test_renders_multiline_summary_on_a_single_metadata_line() -> None:
    document = {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": "feature",
        "version": "0.1.0",
        "summary": "Feature\nname: evil",
    }
    steps = [{"analyze": {"call": "agent", "with": {"agent": "ddd-developer"}, "then": "exit"}}]
    pipeline = Pipeline.model_validate({"document": document, "do": steps})

    content = PipelineMarkdownRenderer().render(pipeline, [], "Delegate each step.")

    assert "- summary: Feature name: evil" in content


def test_renders_call_agent_and_prompt() -> None:
    content = render_document()

    assert "- Type: call" in content
    assert "- Agent: acceptance-qa-analyst" in content
    assert "- Prompt: Analyze requirements" in content


def test_renders_multiline_prompt_inside_list_item() -> None:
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
                "with": {
                    "agent": "ddd-developer",
                    "prompt": "Analyze the case\n- Then: exit\n# heading",
                },
                "then": "exit",
            }
        }
    ]
    pipeline = Pipeline.model_validate({"document": document, "do": steps})

    content = PipelineMarkdownRenderer().render(pipeline, [], "Delegate each step.")
    lines = content.splitlines()

    assert "- Prompt: Analyze the case" in lines
    assert "  - Then: exit" in lines
    assert "  # heading" in lines
    assert lines.count("- Then: exit") == 1


def test_renders_switch_conditions() -> None:
    content = render_document()

    assert "- When needs_info: then ask_user" in content
    assert "- Default: implement" in content


def test_renders_loop_back_transition() -> None:
    content = render_document()

    assert "#### Step 3: ask_user" in content
    assert "- Then: analyze" in content


def test_renders_listen_stop_instruction() -> None:
    content = render_document()

    assert "- Type: listen" in content
    assert "- Wait for one message of type: human.reply" in content


def test_renders_all_fork_branches() -> None:
    content = render_document()

    assert "- Type: fork" in content
    assert "- Branch: tests" in content
    assert "- Branch: quality" in content


def test_renders_nested_branch_steps() -> None:
    content = render_document()

    assert "##### Step 4.1.1: run_tests" in content
    assert "##### Step 4.2.1: run_quality" in content


def test_step_renderer_numbers_steps() -> None:
    lines = PipelineStepMarkdownRenderer().render(build_pipeline().do, prefix="", level=4)
    content = "\n".join(lines)

    assert "#### Step 1: analyze" in content
    assert "#### Step 2: decide" in content
    assert "- Type: fork" in content


def test_renders_mapped_agent_name() -> None:
    agent_names = {"acceptance-qa-analyst": "01-acceptance-qa-analyst"}
    renderer = PipelineMarkdownRenderer(agent_names)

    content = renderer.render(build_pipeline(), [], "Delegate each step.")

    assert "- Agent: 01-acceptance-qa-analyst" in content
    assert "- Agent: ddd-developer" in content


def test_renders_competing_fork_rule() -> None:
    renderer = PipelineMarkdownRenderer()

    content = renderer.render(build_competing_pipeline(), [], "Delegate each step.")

    assert "- Mode: compete" in content
    assert "- Selection: the first finished branch wins and the other branches stop" in content
