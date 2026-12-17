from pydantic import BaseModel, ConfigDict

from application.contracts.repositories.configs import (
    IgnoreRepository,
    MCPConfigRepository,
    RolesRepository,
    RulesRepository,
    SkillsRepository,
)
from entities import IgnoreEntry, MCPConfig, Role, Rule, Skill


class RepositorySet(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    roles_repository: RolesRepository
    rules_repository: RulesRepository
    ignore_repository: IgnoreRepository
    skills_repository: SkillsRepository
    mcp_config_repository: MCPConfigRepository

    def get_roles(self) -> list[Role]:
        roles = self.roles_repository.get_roles()
        return roles

    def get_rules(self) -> list[Rule]:
        rules = self.rules_repository.get_rules()
        return rules

    def get_role_specific_rules(self) -> dict[str, list[Rule]]:
        rules = self.rules_repository.get_role_specific_rules()
        return rules

    def get_ignore_entries(self) -> list[IgnoreEntry]:
        entries = self.ignore_repository.get_ignore_entries()
        return entries

    def get_skills(self) -> list[Skill]:
        skills = self.skills_repository.get_skills()
        return skills

    def get_mcp_config(self) -> MCPConfig:
        mcp_config = self.mcp_config_repository.get_mcp_config()
        return mcp_config
