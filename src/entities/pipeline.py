from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PipelineDocument(BaseModel):
    dsl: str = Field(min_length=1)
    namespace: str = Field(min_length=1)
    name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    summary: str = Field(min_length=1)

    @field_validator("dsl")
    @classmethod
    def validate_dsl(cls, value: str) -> str:
        supported_dsl = "1.0.0"
        if value != supported_dsl:
            raise ValueError(f"Unsupported pipeline dsl version: '{value}', expected '{supported_dsl}'")
        validated = value
        return validated


class CallWith(BaseModel):
    agent: str = Field(min_length=1)
    prompt: str | None = None


class CallTask(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    call: Literal["agent"]
    with_: CallWith = Field(alias="with")
    then: str = Field(default="exit", min_length=1)


class SwitchCase(BaseModel):
    when: str = Field(min_length=1)
    then: str = Field(min_length=1)


class SwitchTask(BaseModel):
    switch: list[SwitchCase] = Field(min_length=1)
    default: str = Field(min_length=1)


class ListenWith(BaseModel):
    type: str = Field(default="human.reply", min_length=1)


class ListenOne(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    with_: ListenWith = Field(alias="with")


class ListenTo(BaseModel):
    one: ListenOne


class ListenSpec(BaseModel):
    to: ListenTo


class ListenTask(BaseModel):
    listen: ListenSpec
    then: str = Field(default="exit", min_length=1)


class ForkBranch(BaseModel):
    name: str = Field(min_length=1)
    do: list[PipelineStep] = Field(min_length=1)

    @model_validator(mode="before")
    @classmethod
    def parse_branch(cls, data: Any) -> Any:
        parsed = data
        is_mapping_entry = isinstance(data, dict) and "do" not in data and len(data) == 1
        if is_mapping_entry:
            name, body = next(iter(data.items()))
            parsed = {"name": name, **body}
        return parsed


class ForkDefinition(BaseModel):
    compete: bool = False
    branches: list[ForkBranch] = Field(min_length=1)


class ForkTask(BaseModel):
    fork: ForkDefinition
    then: str = Field(default="exit", min_length=1)


class PipelineStep(BaseModel):
    name: str = Field(min_length=1)
    task: CallTask | SwitchTask | ListenTask | ForkTask

    @model_validator(mode="before")
    @classmethod
    def parse_step(cls, data: Any) -> Any:
        parsed = data
        is_mapping_entry = isinstance(data, dict) and "task" not in data and len(data) == 1
        if is_mapping_entry:
            name, body = next(iter(data.items()))
            construct_keys = ("call", "switch", "listen", "fork")
            has_construct = isinstance(body, dict) and any(key in body for key in construct_keys)
            if not has_construct:
                raise ValueError(f"Unknown pipeline step construct, expected one of: {', '.join(construct_keys)}")
            parsed = {"name": name, "task": body}
        return parsed


class Pipeline(BaseModel):
    document: PipelineDocument
    do: list[PipelineStep] = Field(min_length=1)

    @property
    def name(self) -> str:
        pipeline_name = self.document.name
        return pipeline_name


ForkBranch.model_rebuild()
PipelineStep.model_rebuild()
Pipeline.model_rebuild()
