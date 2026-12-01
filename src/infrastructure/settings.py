from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    agents_dir: Path = Field(
        default=Path("config/agents"),
        validation_alias="UNI_AGENTS_PATH",
    )

    builder: Literal["Codex", "ZooCode", "ClaudeAgent", "Cline", "OpenHands"] = Field(
        default="ZooCode",
        validation_alias="UNI_BUILDER",
    )

    role_specific_rules_merge_mode: Literal["merge", "skip"] = Field(
        default="merge",
        validation_alias="UNI_ROLE_SPECIFIC_RULES_MERGE_MODE",
    )


settings = Settings()
