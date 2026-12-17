from pathlib import Path

from application.build.builders.base.mcp import NullMCPBuilder
from entities import MCPConfig, MCPServer


def test_null_mcp_builder_does_nothing(tmp_path: Path) -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])

    NullMCPBuilder(tmp_path).build(mcp_config)

    assert list(tmp_path.iterdir()) == []
