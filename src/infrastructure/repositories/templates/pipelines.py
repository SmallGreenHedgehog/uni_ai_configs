from importlib.resources import files
from pathlib import Path

from application.interfaces.repositories import PipelinesTemplateRepository
from entities import AgentConfigTemplate


class PackagePipelinesTemplateRepository(PipelinesTemplateRepository):
    def get_pipeline_templates(self) -> list[AgentConfigTemplate]:
        templates_dir = files("templates") / "pipelines"
        templates: list[AgentConfigTemplate] = []
        for source in sorted(templates_dir.iterdir(), key=lambda item: item.name):
            if source.is_file():
                relative_path = Path("pipelines") / source.name
                content = source.read_text(encoding="utf-8")
                templates.append(AgentConfigTemplate(relative_path=relative_path, content=content))
        return templates
