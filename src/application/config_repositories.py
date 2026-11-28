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
class ConfigRepositories:
    roles: RolesRepository
    rules: RulesRepository
    ignore: IgnoreRepository
    pipelines: PipelinesRepository


@dataclass(frozen=True)
class TemplateRepositories:
    roles: RolesTemplateRepository
    rules: RulesTemplateRepository
    ignore: IgnoreTemplateRepository
    pipelines: PipelinesTemplateRepository
