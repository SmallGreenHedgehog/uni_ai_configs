from pydantic import BaseModel, ConfigDict

from application.contracts.repositories.configs import IgnoreRepository, RolesRepository, RulesRepository


class RepositorySet(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    roles_repository: RolesRepository
    rules_repository: RulesRepository
    ignore_repository: IgnoreRepository
