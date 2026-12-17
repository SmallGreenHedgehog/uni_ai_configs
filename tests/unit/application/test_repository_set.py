from application.contracts.repositories import (
    IgnoreRepository,
    MCPConfigRepository,
    RolesRepository,
    RulesRepository,
    SkillsRepository,
)
from application.repository_set import RepositorySet
from entities import IgnoreEntry, MCPConfig, MCPServer, Role, Rule, Skill


class StubRolesRepository(RolesRepository):
    def get_roles(self) -> list[Role]:
        return []


class StubRulesRepository(RulesRepository):
    def get_rules(self) -> list[Rule]:
        return []

    def get_role_specific_rules(self) -> dict[str, list[Rule]]:
        return {}


class StubIgnoreRepository(IgnoreRepository):
    def get_ignore_entries(self) -> list[IgnoreEntry]:
        return []


class StubSkillsRepository(SkillsRepository):
    def get_skills(self) -> list[Skill]:
        return []


class StubMCPConfigRepository(MCPConfigRepository):
    def __init__(self, mcp_config: MCPConfig) -> None:
        self.__mcp_config = mcp_config

    def get_mcp_config(self) -> MCPConfig:
        return self.__mcp_config


def test_get_mcp_config_delegates_to_mcp_config_repository() -> None:
    mcp_config = MCPConfig(servers=[MCPServer(name="docs", command="npx")])
    repository_set = RepositorySet(
        roles_repository=StubRolesRepository(),
        rules_repository=StubRulesRepository(),
        ignore_repository=StubIgnoreRepository(),
        skills_repository=StubSkillsRepository(),
        mcp_config_repository=StubMCPConfigRepository(mcp_config),
    )

    result = repository_set.get_mcp_config()

    assert result == mcp_config
