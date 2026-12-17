import pytest

from entities import IgnoreEntry, Role, Rule
from tests.acceptance.bindings.common.support.factories import (
    IgnoreFactory,
    McpServerFactory,
    RoleFactory,
    RuleFactory,
    SkillFactory,
)
from tests.acceptance.bindings.common.support.mcp_source import McpServer
from tests.acceptance.bindings.common.support.skills_source import Skill


@pytest.fixture
def default_roles() -> list[Role]:
    roles = RoleFactory.create_defaults()
    return roles


@pytest.fixture
def default_rules() -> list[Rule]:
    rules = RuleFactory.create_defaults()
    return rules


@pytest.fixture
def default_role_specific_rules(default_roles: list[Role]) -> dict[str, list[Rule]]:
    role_slugs = [role.slug for role in default_roles]
    rules = RuleFactory.create_role_specific_defaults(role_slugs)
    return rules


@pytest.fixture
def default_ignore_entries() -> list[IgnoreEntry]:
    entries = IgnoreFactory.create_defaults()
    return entries


@pytest.fixture
def default_skills() -> list[Skill]:
    skills = SkillFactory.create_defaults()
    return skills


@pytest.fixture
def default_mcp_servers() -> list[McpServer]:
    servers = McpServerFactory.create_defaults()
    return servers
