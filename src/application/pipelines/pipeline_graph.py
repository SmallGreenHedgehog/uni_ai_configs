from __future__ import annotations

from entities import ForkTask, PipelineStep, SwitchTask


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
