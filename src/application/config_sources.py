from dataclasses import dataclass

from application.interfaces.repositories import (
    IgnoreRepository,
    IgnoreTemplateRepository,
    PipelinesRepository,
    PipelinesTemplateRepository,
    RolesRepository,
    RolesTemplateRepository,
    RulesRepository,
    RulesTemplateRepository,
)


@dataclass(frozen=True)
class ConfigSources:
    roles: RolesRepository
    rules: RulesRepository
    ignore: IgnoreRepository
    pipelines: PipelinesRepository


@dataclass(frozen=True)
class TemplateSources:
    roles: RolesTemplateRepository
    rules: RulesTemplateRepository
    ignore: IgnoreTemplateRepository
    pipelines: PipelinesTemplateRepository
