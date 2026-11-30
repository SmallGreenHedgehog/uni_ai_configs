from pathlib import Path

from application.builders.base_config_builder import BaseConfigBuilder
from application.config_repositories import ConfigRepositories
from application.interfaces.repositories import (
    IgnoreRepository,
    PipelinesRepository,
    RolesRepository,
    RulesRepository,
)
from entities import IgnoreEntry, Pipeline, Role, Rule


class EmptyRolesRepository(RolesRepository):
    def get_roles(self) -> list[Role]:
        roles: list[Role] = []
        return roles


class EmptyRulesRepository(RulesRepository):
    def get_rules(self) -> list[Rule]:
        rules: list[Rule] = []
        return rules


class EmptyIgnoreRepository(IgnoreRepository):
    def get_ignore_entries(self) -> list[IgnoreEntry]:
        entries: list[IgnoreEntry] = []
        return entries


class EmptyPipelinesRepository(PipelinesRepository):
    def get_pipelines(self) -> list[Pipeline]:
        pipelines: list[Pipeline] = []
        return pipelines


def empty_repositories() -> ConfigRepositories:
    repositories = ConfigRepositories(
        roles=EmptyRolesRepository(),
        rules=EmptyRulesRepository(),
        ignore=EmptyIgnoreRepository(),
        pipelines=EmptyPipelinesRepository(),
    )
    return repositories


class PipelineMarkdownBuilder(BaseConfigBuilder):
    def __init__(
        self,
        frontmatter_entries: list[str] | None = None,
        delegation_instruction: str = "Delegate each step to the matching sub-agent.",
    ) -> None:
        super().__init__(root_dir=Path(), repositories=empty_repositories())
        self.__frontmatter_entries = frontmatter_entries
        self.__delegation_instruction = delegation_instruction

    def _build_roles(self, roles: list[Role]) -> None:
        pass

    def _build_rules(self, rules: list[Rule]) -> None:
        pass

    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None:
        pass

    def _pipeline_frontmatter_entries(self, pipeline: Pipeline) -> list[str]:
        if self.__frontmatter_entries is None:
            entries = super()._pipeline_frontmatter_entries(pipeline)
        else:
            entries = self.__frontmatter_entries
        return entries

    @property
    def _pipelines_dir(self) -> Path:
        pipelines_dir = Path()
        return pipelines_dir

    @property
    def _pipeline_delegation_instruction(self) -> str:
        instruction = self.__delegation_instruction
        return instruction

    @property
    def _success_message(self) -> str:
        message = "Built test config"
        return message


def build_document(name: str = "feature", summary: str = "Feature pipeline") -> dict:
    document = {
        "dsl": "1.0.0",
        "namespace": "uni-ai",
        "name": name,
        "version": "0.1.0",
        "summary": summary,
    }
    return document


def build_pipeline() -> Pipeline:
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
    pipeline = Pipeline.model_validate({"document": build_document(), "do": steps})
    return pipeline


def build_competing_pipeline() -> Pipeline:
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
    pipeline = Pipeline.model_validate({"document": build_document("bugfix", "Bugfix pipeline"), "do": steps})
    return pipeline


def build_content(
    pipeline: Pipeline | None = None,
    frontmatter_entries: list[str] | None = None,
    delegation_instruction: str = "Delegate each step to the matching sub-agent.",
    agent_names: dict[str, str] | None = None,
) -> str:
    builder = PipelineMarkdownBuilder(
        frontmatter_entries=frontmatter_entries,
        delegation_instruction=delegation_instruction,
    )
    target_pipeline = pipeline or build_pipeline()
    content = builder._build_pipeline(target_pipeline, agent_names or {})
    return content


def test_builds_frontmatter_when_entries_given() -> None:
    content = build_content(frontmatter_entries=["name: pipeline-feature", "description: Feature pipeline"])

    assert content.startswith("---\n")
    assert "name: pipeline-feature" in content
    assert "\n---\n\n" in content


def test_omits_frontmatter_when_entries_empty() -> None:
    content = build_content(frontmatter_entries=[])

    assert not content.startswith("---")
    assert content.startswith("Delegate each step to the matching sub-agent.")


def test_places_delegation_instruction_before_body() -> None:
    content = build_content()

    instruction_index = content.index("Delegate each step to the matching sub-agent.")
    heading_index = content.index("## Pipeline: feature")
    assert instruction_index < heading_index


def test_builds_document_metadata() -> None:
    content = build_content()

    assert "## Pipeline: feature" in content
    assert "- dsl: 1.0.0" in content
    assert "- summary: Feature pipeline" in content
    assert "### Execution rules" in content
    assert "### Steps" in content
    assert content.endswith("\n")
    assert not content.endswith("\n\n")


def test_builds_multiline_summary_on_a_single_metadata_line() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(summary="Feature\nname: evil"),
            "do": [{"analyze": {"call": "agent", "with": {"agent": "ddd-developer"}, "then": "exit"}}],
        }
    )

    content = build_content(pipeline=pipeline, frontmatter_entries=[])

    assert "- summary: Feature name: evil" in content


def test_builds_execution_rules_for_both_fork_modes() -> None:
    content = build_content()

    assert (
        "5. fork (parallel): run every branch in an isolated context and wait for all branches, "
        "then continue with the then target." in content
    )
    assert (
        "6. fork (compete): run every branch in an isolated context, take the first finished branch "
        "and stop the others, then continue with the then target." in content
    )


def test_builds_call_agent_and_prompt() -> None:
    content = build_content()

    assert "- Type: call" in content
    assert "- Agent: acceptance-qa-analyst" in content
    assert "- Prompt: Analyze requirements" in content


def test_builds_multiline_prompt_inside_list_item() -> None:
    pipeline = Pipeline.model_validate(
        {
            "document": build_document(),
            "do": [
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
            ],
        }
    )

    content = build_content(pipeline=pipeline, frontmatter_entries=[])
    lines = content.splitlines()

    assert "- Prompt: Analyze the case" in lines
    assert "  - Then: exit" in lines
    assert "  # heading" in lines
    assert lines.count("- Then: exit") == 1


def test_builds_switch_conditions() -> None:
    content = build_content()

    assert "- When needs_info: then ask_user" in content
    assert "- Default: implement" in content


def test_builds_loop_back_transition() -> None:
    content = build_content()

    assert "#### Step 3: ask_user" in content
    assert "- Then: analyze" in content


def test_builds_listen_stop_instruction() -> None:
    content = build_content()

    assert "- Type: listen" in content
    assert "- Wait for one message of type: human.reply" in content


def test_builds_all_fork_branches() -> None:
    content = build_content()

    assert "- Type: fork" in content
    assert "- Branch: tests" in content
    assert "- Branch: quality" in content


def test_builds_nested_branch_steps() -> None:
    content = build_content()

    assert "##### Step 4.1.1: run_tests" in content
    assert "##### Step 4.2.1: run_quality" in content


def test_builds_parallel_fork_mode_and_selection() -> None:
    content = build_content()

    assert "- Mode: parallel" in content
    assert "- Selection: all branches must finish before the pipeline continues" in content


def test_numbers_steps() -> None:
    content = build_content()

    assert "#### Step 1: analyze" in content
    assert "#### Step 2: decide" in content
    assert "#### Step 3: ask_user" in content
    assert "#### Step 4: implement" in content


def test_builds_mapped_agent_name() -> None:
    content = build_content(agent_names={"acceptance-qa-analyst": "01-acceptance-qa-analyst"})

    assert "- Agent: 01-acceptance-qa-analyst" in content
    assert "- Agent: ddd-developer" in content


def test_builds_competing_fork_mode_and_selection() -> None:
    content = build_content(pipeline=build_competing_pipeline(), frontmatter_entries=[])

    assert "- Mode: compete" in content
    assert "- Selection: the first finished branch wins and the other branches stop" in content
