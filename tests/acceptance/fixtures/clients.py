import pytest

from tests.acceptance.support.clients import (
    BuildClient,
    ClaudeAgentConfigFileClient,
    ClineAgentConfigFileClient,
    CodexConfigFileClient,
    IgnoreFileClient,
    InitClient,
    JsonFileClient,
    MarkdownFileClient,
    OpenHandsSubagentFileClient,
    YamlFileClient,
)


@pytest.fixture
def build_client() -> BuildClient:
    client = BuildClient()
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
def cline_agent_config_file_client() -> ClineAgentConfigFileClient:
    client = ClineAgentConfigFileClient()
    return client


@pytest.fixture
def json_file_client() -> JsonFileClient:
    client = JsonFileClient()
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
