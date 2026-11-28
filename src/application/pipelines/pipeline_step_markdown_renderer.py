from __future__ import annotations

from entities import CallTask, ForkTask, ListenTask, PipelineStep, SwitchTask


class PipelineStepMarkdownRenderer:
    def render(self, steps: list[PipelineStep], prefix: str, level: int) -> list[str]:
        lines: list[str] = []
        for index, step in enumerate(steps, start=1):
            if index > 1:
                lines.append("")
            number = f"{prefix}{index}"
            lines.extend(self.__render_step(step, number, level))
        return lines

    def __render_step(self, step: PipelineStep, number: str, level: int) -> list[str]:
        lines = [f"{'#' * level} Step {number}: {step.name}", ""]
        task = step.task
        if isinstance(task, CallTask):
            lines.extend(self.__render_call(task))
        elif isinstance(task, SwitchTask):
            lines.extend(self.__render_switch(task))
        elif isinstance(task, ListenTask):
            lines.extend(self.__render_listen(task))
        else:
            lines.extend(self.__render_fork(task, number, level))
        return lines

    @staticmethod
    def __render_call(task: CallTask) -> list[str]:
        lines = ["- Type: call", f"- Agent: {task.with_.agent}"]
        if task.with_.prompt is not None:
            lines.append(f"- Prompt: {task.with_.prompt}")
        lines.append(f"- Then: {task.then}")
        return lines

    @staticmethod
    def __render_switch(task: SwitchTask) -> list[str]:
        lines = ["- Type: switch"]
        for case in task.switch:
            lines.append(f"- When {case.when}: then {case.then}")
        lines.append(f"- Default: {task.default}")
        return lines

    @staticmethod
    def __render_listen(task: ListenTask) -> list[str]:
        message_type = task.listen.to.one.with_.type
        lines = [
            "- Type: listen",
            f"- Wait for one message of type: {message_type}",
            f"- Then: {task.then}",
        ]
        return lines

    @staticmethod
    def __render_fork(task: ForkTask, number: str, level: int) -> list[str]:
        mode = "compete" if task.fork.compete else "parallel"
        lines = ["- Type: fork", f"- Mode: {mode}", f"- Then: {task.then}"]
        for branch_index, branch in enumerate(task.fork.branches, start=1):
            if branch_index > 1:
                lines.append("")
            lines.append(f"- Branch: {branch.name}")
            lines.append("")
            nested_renderer = PipelineStepMarkdownRenderer()
            prefix = f"{number}.{branch_index}."
            lines.extend(nested_renderer.render(branch.do, prefix=prefix, level=level + 1))
        return lines
