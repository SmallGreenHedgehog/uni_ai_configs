from pydantic import BaseModel, Field

type MCPServerRecord = dict[str, str | list[str] | dict[str, str] | int | bool | None]


class MCPServer(BaseModel):
    name: str = Field(min_length=1)
    command: str = Field(min_length=1)
    args: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)
    allowed_tools: list[str] = Field(default_factory=list)
    disabled: bool = False
    timeout: int | None = None


class MCPConfig(BaseModel):
    servers: list[MCPServer] = Field(default_factory=list)
