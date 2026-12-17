from pathlib import Path
from typing import Self

from pydantic import BaseModel, Field

from tests.acceptance.bindings.common.support.clients.mcp import McpFileClient


class McpServer(BaseModel):
    name: str
    command: str
    args: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)
    always_allow: list[str] = Field(default_factory=list)
    disabled: bool = False
    timeout: int | None = None

    @classmethod
    def from_entry(cls, name: str, entry: dict) -> Self:
        server = cls(
            name=name,
            command=entry.get("command", ""),
            args=list(entry.get("args", [])),
            env=dict(entry.get("env", {})),
            always_allow=list(entry.get("alwaysAllow", [])),
            disabled=bool(entry.get("disabled", False)),
            timeout=entry.get("timeout"),
        )
        return server

    def to_entry(self) -> dict:
        entry = {
            "command": self.command,
            "args": list(self.args),
            "env": dict(self.env),
            "alwaysAllow": list(self.always_allow),
            "disabled": self.disabled,
            "timeout": self.timeout,
        }
        return entry


def read_source_mcp_servers(agents_dir: Path, mcp_file_client: McpFileClient) -> list[McpServer]:
    path = agents_dir / "mcp.json"
    servers: list[McpServer] = []
    if path.is_file():
        entries = mcp_file_client.read_servers(path)
        servers = [McpServer.from_entry(name, entry) for name, entry in entries.items()]
    return servers


def write_source_mcp_servers(
    agents_dir: Path,
    servers: list[McpServer],
    mcp_file_client: McpFileClient,
) -> None:
    entries = {server.name: server.to_entry() for server in servers}
    path = agents_dir / "mcp.json"
    mcp_file_client.write_servers(path, entries)


def replace_source_mcp_servers(
    agents_dir: Path,
    servers: list[McpServer],
    mcp_file_client: McpFileClient,
) -> None:
    remove_source_mcp_servers(agents_dir)
    write_source_mcp_servers(agents_dir, servers, mcp_file_client)


def remove_source_mcp_servers(agents_dir: Path) -> None:
    path = agents_dir / "mcp.json"
    path.unlink(missing_ok=True)
