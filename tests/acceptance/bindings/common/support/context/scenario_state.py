from pydantic import BaseModel, Field


class ScenarioState(BaseModel):
    command_output: str = ""
    command_error: str = ""
    exit_code: int | None = None
    loaded_source_format: str | None = None
    file_mtimes: dict[str, int] = Field(default_factory=dict)
    role_specific_rule_filename: str = ""
    role_specific_rules_merge_mode_build: str | None = None
