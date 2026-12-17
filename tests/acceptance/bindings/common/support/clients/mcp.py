from pathlib import Path

from tests.acceptance.bindings.common.support.clients.file import JsonFileClient


class McpFileClient(JsonFileClient):
    def read_servers(self, path: Path) -> dict[str, dict]:
        document = self.read(path)
        servers = document.get("mcpServers", {})
        return servers

    def write_servers(self, path: Path, servers: dict[str, dict]) -> None:
        document = {"mcpServers": servers}
        self.write(path, document)
