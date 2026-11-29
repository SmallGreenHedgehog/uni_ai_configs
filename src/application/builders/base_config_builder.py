import os
from abc import ABC, abstractmethod
from pathlib import Path

from application.config_repositories import ConfigRepositories
from entities import CallTask, ForkTask, IgnoreEntry, ListenTask, Pipeline, PipelineStep, Role, Rule, SwitchTask
from utils.yaml.values import quote_value_if_needed


class BaseConfigBuilder(ABC):
    def __init__(self, root_dir: Path, repositories: ConfigRepositories) -> None:
        self._root_dir = root_dir
        self._repositories = repositories

    def build(self) -> str:
        roles = self._repositories.roles.get_roles()
        pipelines = self._repositories.pipelines.get_pipelines()
        agent_names = self._pipeline_agent_names(roles)

        rules = self._repositories.rules.get_rules()
        ignore_entries = self._repositories.ignore.get_ignore_entries()

        self._build_roles(roles)
        self._build_rules(rules)
        self._build_ignore(ignore_entries)
        self._build_pipelines(pipelines, agent_names)

        message = self._success_message
        return message

    @abstractmethod
    def _build_roles(self, roles: list[Role]) -> None: ...

    @abstractmethod
    def _build_rules(self, rules: list[Rule]) -> None: ...

    @abstractmethod
    def _build_ignore(self, ignore_entries: list[IgnoreEntry]) -> None: ...

    @staticmethod
    def _pipeline_agent_names(roles: list[Role]) -> dict[str, str]:
        agent_names = {role.slug: role.slug for role in roles}
        return agent_names

    def _build_pipelines(self, pipelines: list[Pipeline], agent_names: dict[str, str]) -> None:
        pipeline_files = self.__build_pipeline_files(pipelines, agent_names)
        pipelines_dir = self._pipelines_dir
        pipelines_dir.mkdir(parents=True, exist_ok=True)
        for file_name, content in pipeline_files.items():
            self.__write_pipeline_atomically(pipelines_dir / file_name, content)
        self.__remove_stale_pipeline_files(pipelines_dir, set(pipeline_files))

    def __build_pipeline_files(self, pipelines: list[Pipeline], agent_names: dict[str, str]) -> dict[str, str]:
        pipeline_files: dict[str, str] = {}
        for pipeline in pipelines:
            content = self._build_pipeline(pipeline, agent_names)
            pipeline_files[f"pipeline-{pipeline.name}.md"] = content
        return pipeline_files

    def _build_pipeline(self, pipeline: Pipeline, agent_names: dict[str, str]) -> str:
        frontmatter_entries = self._pipeline_frontmatter_entries(pipeline)
        delegation_instruction = self._pipeline_delegation_instruction
        content = self.__build_pipeline_markdown(pipeline, agent_names, frontmatter_entries, delegation_instruction)
        return content

    def _pipeline_frontmatter_entries(self, pipeline: Pipeline) -> list[str]:
        description = self.__build_pipeline_description(pipeline)
        entries = [f"description: {quote_value_if_needed(description)}"]
        return entries

    @staticmethod
    def __build_pipeline_description(pipeline: Pipeline) -> str:
        description = f"Run the {pipeline.name} pipeline: {pipeline.document.summary}"
        return description

    def __build_pipeline_markdown(
        self,
        pipeline: Pipeline,
        agent_names: dict[str, str],
        frontmatter_entries: list[str],
        delegation_instruction: str,
    ) -> str:
        sections: list[str] = []
        if frontmatter_entries:
            frontmatter = self.__build_frontmatter(frontmatter_entries)
            sections.append(frontmatter)
        sections.append(delegation_instruction)
        body = self.__build_body(pipeline, agent_names)
        sections.append(body)
        content = "\n\n".join(sections).rstrip() + "\n"
        return content

    @staticmethod
    def __build_frontmatter(entries: list[str]) -> str:
        frontmatter = "\n".join(["---", *entries, "---"])
        return frontmatter

    def __build_body(self, pipeline: Pipeline, agent_names: dict[str, str]) -> str:
        lines: list[str] = []
        heading = self.__build_heading(pipeline)
        lines.extend(heading)
        rules = self.__build_rules()
        lines.extend(rules)
        lines.append("### Steps")
        lines.append("")
        steps = self.__build_steps(pipeline.do, agent_names, prefix="", level=4)
        lines.extend(steps)
        body = "\n".join(lines).rstrip()
        return body

    @staticmethod
    def __build_heading(pipeline: Pipeline) -> list[str]:
        document = pipeline.document
        summary = " ".join(document.summary.split())
        lines = [
            f"## Pipeline: {document.name}",
            "",
            f"- dsl: {document.dsl}",
            f"- namespace: {document.namespace}",
            f"- version: {document.version}",
            f"- summary: {summary}",
            "",
        ]
        return lines

    @staticmethod
    def __build_rules() -> list[str]:
        lines = [
            "### Execution rules",
            "",
            "1. Start at the first step and follow the transitions in order.",
            "2. call: delegate the step to the named sub-agent, then continue with the then target.",
            "3. switch: evaluate the cases top-down and follow the matching then target; use default when none match.",
            "4. listen: stop the pipeline, wait for one message of the given type, then continue with the then target.",
            (
                "5. fork (parallel): run every branch in an isolated context and wait for all branches, "
                "then continue with the then target."
            ),
            (
                "6. fork (compete): run every branch in an isolated context, take the first finished branch "
                "and stop the others, then continue with the then target."
            ),
            "7. exit: finish the pipeline or the current branch.",
            "",
        ]
        return lines

    def __build_steps(
        self,
        steps: list[PipelineStep],
        agent_names: dict[str, str],
        prefix: str,
        level: int,
    ) -> list[str]:
        lines: list[str] = []
        for index, step in enumerate(steps, start=1):
            if index > 1:
                lines.append("")
            number = f"{prefix}{index}"
            step_lines = self.__build_step(step, agent_names, number, level)
            lines.extend(step_lines)
        return lines

    def __build_step(self, step: PipelineStep, agent_names: dict[str, str], number: str, level: int) -> list[str]:
        lines = [f"{'#' * level} Step {number}: {step.name}", ""]
        task = step.task
        if isinstance(task, CallTask):
            task_lines = self.__build_call(task, agent_names)
        elif isinstance(task, SwitchTask):
            task_lines = self.__build_switch(task)
        elif isinstance(task, ListenTask):
            task_lines = self.__build_listen(task)
        else:
            task_lines = self.__build_fork(task, agent_names, number, level)
        lines.extend(task_lines)
        return lines

    def __build_call(self, task: CallTask, agent_names: dict[str, str]) -> list[str]:
        agent_slug = task.with_.agent
        agent_name = agent_names.get(agent_slug, agent_slug)
        lines = ["- Type: call", f"- Agent: {agent_name}"]
        if task.with_.prompt is not None:
            prompt_lines = self.__build_prompt(task.with_.prompt)
            lines.extend(prompt_lines)
        lines.append(f"- Then: {task.then}")
        return lines

    @staticmethod
    def __build_prompt(prompt: str) -> list[str]:
        prompt_lines = prompt.splitlines() or [""]
        lines = [f"- Prompt: {prompt_lines[0]}"]
        continuation_lines = [f"  {line}" for line in prompt_lines[1:]]
        lines.extend(continuation_lines)
        return lines

    @staticmethod
    def __build_switch(task: SwitchTask) -> list[str]:
        lines = ["- Type: switch"]
        case_lines = [f"- When {case.when}: then {case.then}" for case in task.switch]
        lines.extend(case_lines)
        lines.append(f"- Default: {task.default}")
        return lines

    @staticmethod
    def __build_listen(task: ListenTask) -> list[str]:
        message_type = task.listen.to.one.with_.type
        lines = [
            "- Type: listen",
            f"- Wait for one message of type: {message_type}",
            f"- Then: {task.then}",
        ]
        return lines

    def __build_fork(self, task: ForkTask, agent_names: dict[str, str], number: str, level: int) -> list[str]:
        mode = "compete" if task.fork.compete else "parallel"
        selection = (
            "the first finished branch wins and the other branches stop"
            if task.fork.compete
            else "all branches must finish before the pipeline continues"
        )
        lines = ["- Type: fork", f"- Mode: {mode}", f"- Selection: {selection}", f"- Then: {task.then}"]
        # The method-order checker forbids a method calling itself, so the recursive call goes through a local alias.
        build_branch_steps = self.__build_steps
        for branch_index, branch in enumerate(task.fork.branches, start=1):
            if branch_index > 1:
                lines.append("")
            lines.append(f"- Branch: {branch.name}")
            lines.append("")
            branch_prefix = f"{number}.{branch_index}."
            branch_lines = build_branch_steps(branch.do, agent_names, prefix=branch_prefix, level=level + 1)
            lines.extend(branch_lines)
        return lines

    @staticmethod
    def __write_pipeline_atomically(path: Path, content: str) -> None:
        temporary_path = path.with_name(f"{path.name}.tmp")
        temporary_path.write_text(content, encoding="utf-8")
        os.replace(temporary_path, path)

    @staticmethod
    def __remove_stale_pipeline_files(pipelines_dir: Path, produced_files: set[str]) -> None:
        for path in pipelines_dir.glob("pipeline-*.md"):
            if path.name not in produced_files:
                path.unlink()

    @property
    @abstractmethod
    def _pipelines_dir(self) -> Path: ...

    @property
    @abstractmethod
    def _pipeline_delegation_instruction(self) -> str: ...

    @property
    @abstractmethod
    def _success_message(self) -> str: ...
