from polyfactory.factories.pydantic_factory import ModelFactory

from tests.acceptance.bindings.common.support.mcp_source import McpServer


class McpServerFactory(ModelFactory[McpServer]):
    __model__ = McpServer

    name = "docs"
    command = "npx"
    args = ["-y", "@modelcontextprotocol/server-docs"]
    env = {"DOCS_API_KEY": "local-token"}
    always_allow = ["search", "fetch_page"]
    disabled = False
    timeout = 30

    @classmethod
    def create_defaults(cls) -> list[McpServer]:
        servers = [
            cls.build(),
            cls.build(
                name="fetch",
                command="uvx",
                args=["mcp-server-fetch"],
                env={"FETCH_TIMEOUT": "15"},
                always_allow=["fetch"],
                disabled=True,
                timeout=60,
            ),
        ]
        return servers
