from __future__ import annotations

from application.pipelines.pipeline_step_markdown_renderer import PipelineStepMarkdownRenderer
from entities import Pipeline


class PipelineMarkdownRenderer:
    def render(
        self,
        pipeline: Pipeline,
        frontmatter_entries: list[str],
        delegation_instruction: str,
    ) -> str:
        sections: list[str] = []
        if frontmatter_entries:
            sections.append(self.__render_frontmatter(frontmatter_entries))
        sections.append(delegation_instruction)
        sections.append(self.__render_body(pipeline))
        content = "\n\n".join(sections).rstrip() + "\n"
        return content

    @staticmethod
    def __render_frontmatter(entries: list[str]) -> str:
        frontmatter = "\n".join(["---", *entries, "---"])
        return frontmatter

    def __render_body(self, pipeline: Pipeline) -> str:
        lines: list[str] = []
        lines.extend(self.__render_heading(pipeline))
        lines.extend(self.__render_rules())
        lines.append("### Steps")
        lines.append("")
        step_renderer = PipelineStepMarkdownRenderer()
        lines.extend(step_renderer.render(pipeline.do, prefix="", level=4))
        body = "\n".join(lines).rstrip()
        return body

    @staticmethod
    def __render_heading(pipeline: Pipeline) -> list[str]:
        document = pipeline.document
        lines = [
            f"## Pipeline: {document.name}",
            "",
            f"- dsl: {document.dsl}",
            f"- namespace: {document.namespace}",
            f"- version: {document.version}",
            f"- summary: {document.summary}",
            "",
        ]
        return lines

    @staticmethod
    def __render_rules() -> list[str]:
        lines = [
            "### Execution rules",
            "",
            "1. Start at the first step and follow the transitions in order.",
            "2. call: delegate the step to the named sub-agent, then continue with the then target.",
            "3. switch: evaluate the cases top-down and follow the matching then target; use default when none match.",
            "4. listen: stop the pipeline, wait for one message of the given type, then continue with the then target.",
            "5. fork: run every branch in parallel in an isolated context, then continue with the then target.",
            "6. exit: finish the pipeline or the current branch.",
            "",
        ]
        return lines
