from pydantic import BaseModel, Field


class ScenarioState(BaseModel):
    command_output: str = ""
    file_mtimes: dict[str, int] = Field(default_factory=dict)
    role_specific_rule_filename: str = ""
    role_rules_fallback_build_mode: str | None = None
