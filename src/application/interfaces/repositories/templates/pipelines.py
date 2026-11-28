from abc import ABC, abstractmethod

from entities import AgentConfigTemplate


class PipelinesTemplateRepository(ABC):
    @abstractmethod
    def get_pipeline_templates(self) -> list[AgentConfigTemplate]: ...
