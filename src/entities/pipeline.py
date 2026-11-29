from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator
from pydantic_core import InitErrorDetails, PydanticCustomError


class PipelineDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dsl: str = Field(min_length=1)
    namespace: str = Field(min_length=1)
    name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    summary: str = Field(min_length=1)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        allowed_pattern = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
        if not allowed_pattern.fullmatch(value):
            raise ValueError(f"Pipeline name '{value}' must match pattern '^[a-z0-9][a-z0-9_-]*$'")
        validated = value
        return validated

    @field_validator("dsl")
    @classmethod
    def validate_dsl(cls, value: str) -> str:
        supported_dsl = "1.0.0"
        if value != supported_dsl:
            raise ValueError(f"Unsupported pipeline dsl version: '{value}', expected '{supported_dsl}'")
        validated = value
        return validated


class CallWith(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agent: str = Field(min_length=1)
    prompt: str | None = None


class CallTask(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    call: Literal["agent"]
    with_: CallWith = Field(alias="with")
    then: str = Field(default="exit", min_length=1)


class SwitchCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    when: str = Field(min_length=1)
    then: str = Field(min_length=1)


class SwitchTask(BaseModel):
    model_config = ConfigDict(extra="forbid")

    switch: list[SwitchCase] = Field(min_length=1)
    default: str = Field(min_length=1)


class ListenWith(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str = Field(default="human.reply", min_length=1)


class ListenOne(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    with_: ListenWith = Field(alias="with")


class ListenTo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    one: ListenOne


class ListenSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    to: ListenTo


class ListenTask(BaseModel):
    model_config = ConfigDict(extra="forbid")

    listen: ListenSpec
    then: str = Field(default="exit", min_length=1)


class ForkBranch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    do: list[PipelineStep] = Field(min_length=1)

    @model_validator(mode="before")
    @classmethod
    def parse_branch(cls, data: Any) -> Any:
        parsed = data
        is_mapping_entry = isinstance(data, dict) and len(data) == 1
        if is_mapping_entry:
            name, body = next(iter(data.items()))
            if not isinstance(body, dict):
                raise ValueError(f"Fork branch '{name}' must be a mapping with a 'do' list")
            parsed = {"name": name, **body}
        return parsed


class ForkDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    compete: bool = False
    branches: list[ForkBranch] = Field(min_length=1)


class ForkTask(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fork: ForkDefinition
    then: str = Field(default="exit", min_length=1)


class PipelineStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    task: CallTask | SwitchTask | ListenTask | ForkTask

    @model_validator(mode="before")
    @classmethod
    def parse_step(cls, data: Any) -> Any:
        parsed = data
        is_mapping_entry = isinstance(data, dict) and len(data) == 1
        if is_mapping_entry:
            name, body = next(iter(data.items()))
            task = cls.__parse_task(name, body)
            parsed = {"name": name, "task": task}
        return parsed

    @classmethod
    def __parse_task(cls, name: str, body: Any) -> BaseModel:
        construct_tasks = {"call": CallTask, "switch": SwitchTask, "listen": ListenTask, "fork": ForkTask}
        constructs = [construct for construct in construct_tasks if isinstance(body, dict) and construct in body]
        if len(constructs) > 1:
            raise ValueError(f"Pipeline step '{name}' has conflicting constructs: {', '.join(constructs)}")
        if not constructs:
            raise ValueError(f"Unknown pipeline step construct, expected one of: {', '.join(construct_tasks)}")
        task_class = construct_tasks[constructs[0]]
        task = task_class.model_validate(body)
        return task

    @property
    def agent_slug(self) -> str | None:
        task = self.task
        agent_slug = task.with_.agent if isinstance(task, CallTask) else None
        return agent_slug


class Pipeline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document: PipelineDocument
    do: list[PipelineStep] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_graph(self) -> Pipeline:
        pending_scopes = [self.do]
        while pending_scopes:
            steps = pending_scopes.pop()
            self.__validate_scope(steps)
            pending_scopes.extend(self.__nested_scopes(steps))
        validated = self
        return validated

    def __validate_scope(self, steps: list[PipelineStep]) -> None:
        steps_by_name = self.__index_steps(steps)
        self.__validate_targets(steps, steps_by_name)
        self.__validate_cycles(steps_by_name)

    def __index_steps(self, steps: list[PipelineStep]) -> dict[str, PipelineStep]:
        steps_by_name: dict[str, PipelineStep] = {}
        for step in steps:
            if step.name in steps_by_name:
                raise ValueError(f"Pipeline '{self.name}': step '{step.name}': duplicate step name")
            steps_by_name[step.name] = step
        return steps_by_name

    def __validate_targets(self, steps: list[PipelineStep], steps_by_name: dict[str, PipelineStep]) -> None:
        for step in steps:
            for target in PipelineGraph.targets(step):
                is_known = target == "exit" or target in steps_by_name
                if not is_known:
                    raise ValueError(
                        f"Pipeline '{self.name}': step '{step.name}': unknown transition target '{target}'"
                    )

    def __validate_cycles(self, steps_by_name: dict[str, PipelineStep]) -> None:
        graph = PipelineGraph(steps_by_name)
        for cycle in graph.cycles():
            if not PipelineGraph.has_switch_exit(cycle, steps_by_name):
                cycle_entry = min(cycle)
                raise ValueError(
                    f"Pipeline '{self.name}': step '{cycle_entry}': cycle has no switch that leaves the loop"
                )

    @staticmethod
    def __nested_scopes(steps: list[PipelineStep]) -> list[list[PipelineStep]]:
        scopes: list[list[PipelineStep]] = []
        for step in steps:
            scopes.extend(PipelineGraph.branch_scopes(step))
        return scopes

    @property
    def name(self) -> str:
        pipeline_name = self.document.name
        return pipeline_name

    def all_steps(self) -> list[PipelineStep]:
        steps: list[PipelineStep] = []
        pending_scopes = [self.do]
        while pending_scopes:
            scope = pending_scopes.pop()
            steps.extend(scope)
            for step in scope:
                pending_scopes.extend(PipelineGraph.branch_scopes(step))
        return steps


class PipelineGraph:
    def __init__(self, steps_by_name: dict[str, PipelineStep]) -> None:
        self.__steps_by_name = steps_by_name

    def cycles(self) -> list[set[str]]:
        names = list(self.__steps_by_name)
        adjacency: dict[str, list[str]] = {}
        for name, step in self.__steps_by_name.items():
            adjacency[name] = [target for target in PipelineGraph.targets(step) if target in self.__steps_by_name]
        reachable: dict[str, set[str]] = {}
        for name in names:
            visited: set[str] = set()
            pending = list(adjacency[name])
            while pending:
                current = pending.pop()
                if current not in visited:
                    visited.add(current)
                    pending.extend(adjacency[current])
            reachable[name] = visited
        scopes: dict[str, set[str]] = {}
        for name in names:
            reached = reachable[name]
            if name in reached:
                scope = {other for other in reached if name in reachable[other]}
                scope.add(name)
                scope_key = min(scope)
                scopes.setdefault(scope_key, scope)
        cycle_scopes = list(scopes.values())
        return cycle_scopes

    @staticmethod
    def targets(step: PipelineStep) -> list[str]:
        task = step.task
        if isinstance(task, SwitchTask):
            targets = [case.then for case in task.switch]
            targets.append(task.default)
        else:
            targets = [task.then]
        return targets

    @staticmethod
    def has_switch_exit(cycle: set[str], steps_by_name: dict[str, PipelineStep]) -> bool:
        has_exit = False
        for name in cycle:
            step = steps_by_name[name]
            if isinstance(step.task, SwitchTask):
                leaving = [target for target in PipelineGraph.targets(step) if target == "exit" or target not in cycle]
                if leaving:
                    has_exit = True
                    break
        return has_exit

    @staticmethod
    def branch_scopes(step: PipelineStep) -> list[list[PipelineStep]]:
        scopes = []
        if isinstance(step.task, ForkTask):
            scopes = [branch.do for branch in step.task.fork.branches]
        return scopes


ForkBranch.model_rebuild()
PipelineStep.model_rebuild()
Pipeline.model_rebuild()


class PipelineCollection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pipelines: list[Pipeline]

    @model_validator(mode="after")
    def validate_unique_names(self) -> PipelineCollection:
        seen_names: set[str] = set()
        validated = self
        for index, pipeline in enumerate(self.pipelines):
            if pipeline.name in seen_names:
                raise self.__duplicate_name_error(pipeline, index)
            seen_names.add(pipeline.name)
        return validated

    @staticmethod
    def __duplicate_name_error(pipeline: Pipeline, index: int) -> ValidationError:
        duplicate_error = InitErrorDetails(
            type=PydanticCustomError(
                "duplicate_pipeline_name",
                "Pipeline '{name}': duplicate pipeline name",
                {"name": pipeline.name},
            ),
            loc=("pipelines", index),
            input=pipeline,
        )
        error = ValidationError.from_exception_data(title="PipelineCollection", line_errors=[duplicate_error])
        return error
