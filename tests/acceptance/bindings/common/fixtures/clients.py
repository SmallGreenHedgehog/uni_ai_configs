import pytest

from tests.acceptance.bindings.build.facades.claude_agent.support.clients import ClaudeAgentConfigFileClient
from tests.acceptance.bindings.build.facades.cline.support.clients import ClineSkillFileClient
from tests.acceptance.bindings.build.facades.codex.support.clients import CodexConfigFileClient
from tests.acceptance.bindings.build.facades.openhands.support.clients import OpenHandsSubagentFileClient
from tests.acceptance.bindings.common.support.clients import (
    BuildClient,
    IgnoreFileClient,
    InitClient,
    JsonFileClient,
    MarkdownFileClient,
    McpFileClient,
    YamlFileClient,
)
from tests.acceptance.bindings.common.support.context import ScenarioState


@pytest.fixture
def build_client(scenario_state: ScenarioState) -> BuildClient:
    client = BuildClient(role_specific_rules_merge_mode=scenario_state.role_specific_rules_merge_mode_build)
    return client


@pytest.fixture
def init_client() -> InitClient:
    client = InitClient()
    return client


@pytest.fixture
def codex_config_file_client() -> CodexConfigFileClient:
    client = CodexConfigFileClient()
    return client


@pytest.fixture
def claude_agent_config_file_client() -> ClaudeAgentConfigFileClient:
    client = ClaudeAgentConfigFileClient()
    return client


@pytest.fixture
def cline_skill_file_client() -> ClineSkillFileClient:
    client = ClineSkillFileClient()
    return client


@pytest.fixture
def json_file_client() -> JsonFileClient:
    client = JsonFileClient()
    return client


@pytest.fixture
def mcp_file_client() -> McpFileClient:
    client = McpFileClient()
    return client


@pytest.fixture
def openhands_subagent_file_client() -> OpenHandsSubagentFileClient:
    client = OpenHandsSubagentFileClient()
    return client


@pytest.fixture
def yaml_file_client() -> YamlFileClient:
    client = YamlFileClient()
    return client


@pytest.fixture
def markdown_file_client() -> MarkdownFileClient:
    client = MarkdownFileClient()
    return client


@pytest.fixture
def ignore_file_client() -> IgnoreFileClient:
    client = IgnoreFileClient()
    return client
