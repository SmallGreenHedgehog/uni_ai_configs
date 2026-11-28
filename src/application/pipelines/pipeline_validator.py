from __future__ import annotations

from application.pipelines.pipeline_graph import PipelineGraph
from entities import CallTask, Pipeline, PipelineStep


class PipelineValidationError(Exception):
    pass


class PipelineValidator:
    def validate_pipelines(self, pipelines: list[Pipeline], agent_names: set[str]) -> None:
        for pipeline in pipelines:
            self.__validate_pipeline(pipeline, agent_names)

    def __validate_pipeline(self, pipeline: Pipeline, agent_names: set[str]) -> None:
        pipeline_name = pipeline.document.name
        pending = [pipeline.do]
        while pending:
            steps = pending.pop()
            nested_scopes = self.__validate_scope(pipeline_name, steps, agent_names)
            pending.extend(nested_scopes)

    def __validate_scope(
        self,
        pipeline_name: str,
        steps: list[PipelineStep],
        agent_names: set[str],
    ) -> list[list[PipelineStep]]:
        if not steps:
            raise PipelineValidationError(f"Pipeline '{pipeline_name}': 'do' must not be empty")
        steps_by_name = self.__index_steps(pipeline_name, steps)
        nested_scopes: list[list[PipelineStep]] = []
        for step in steps:
            self.__validate_step(pipeline_name, step, steps_by_name, agent_names)
            nested_scopes.extend(PipelineGraph.branch_scopes(step))
        graph = PipelineGraph(steps_by_name)
        self.__validate_cycles(pipeline_name, graph, steps_by_name)
        return nested_scopes

    @staticmethod
    def __index_steps(pipeline_name: str, steps: list[PipelineStep]) -> dict[str, PipelineStep]:
        steps_by_name: dict[str, PipelineStep] = {}
        for step in steps:
            if step.name in steps_by_name:
                raise PipelineValidationError(f"Pipeline '{pipeline_name}': step '{step.name}': duplicate step name")
            steps_by_name[step.name] = step
        return steps_by_name

    def __validate_step(
        self,
        pipeline_name: str,
        step: PipelineStep,
        steps_by_name: dict[str, PipelineStep],
        agent_names: set[str],
    ) -> None:
        for target in PipelineGraph.targets(step):
            is_known = target == "exit" or target in steps_by_name
            if not is_known:
                raise PipelineValidationError(
                    f"Pipeline '{pipeline_name}': step '{step.name}': unknown transition target '{target}'"
                )
        self.__validate_agent(pipeline_name, step, agent_names)

    @staticmethod
    def __validate_agent(pipeline_name: str, step: PipelineStep, agent_names: set[str]) -> None:
        task = step.task
        if isinstance(task, CallTask) and task.with_.agent not in agent_names:
            raise PipelineValidationError(
                f"Pipeline '{pipeline_name}': step '{step.name}': unknown agent '{task.with_.agent}'"
            )

    @staticmethod
    def __validate_cycles(
        pipeline_name: str,
        graph: PipelineGraph,
        steps_by_name: dict[str, PipelineStep],
    ) -> None:
        for cycle in graph.cycles():
            if not PipelineGraph.has_switch_exit(cycle, steps_by_name):
                cycle_entry = min(cycle)
                raise PipelineValidationError(
                    f"Pipeline '{pipeline_name}': step '{cycle_entry}': cycle has no switch that leaves the loop"
                )
