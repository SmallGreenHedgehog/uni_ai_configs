from pathlib import Path

from pytest_bdd import parsers, then

from infrastructure.repositories import YamlRolesRepository
from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.base.support.expectations.skills import (
    extract_skill_names,
    find_missing_names,
)
from tests.acceptance.bindings.build.builders.cline.support.expectations.skills import (
    build_cline_role_skill_names,
    build_cline_skill_directory_names,
)
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.skills_source import read_source_skills
from tests.utils.filesystem import read_directory_names, read_subdirectory_names


@then("каталог .cline/skills содержит навыки ролей")
def cline_skills_contain_role_skills(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    expected_names = build_cline_role_skill_names(roles)
    subdirectory_names = read_subdirectory_names(agent_settings.skills_dir(workspace))
    missing_names = find_missing_names(subdirectory_names, expected_names)
    assert missing_names == []


@then(parsers.parse("каталог {skills_dir} содержит только подкаталоги с именами исходных скилов и навыки ролей"))
def cline_skills_dir_contains_source_and_role_skills(
    skills_dir: str,
    workspace: Path,
    markdown_file_client,
) -> None:
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    source_skill_names = extract_skill_names(source_skills)
    expected_names = build_cline_skill_directory_names(roles, source_skill_names)
    entry_names = read_directory_names(workspace / skills_dir)
    assert entry_names == expected_names


@then("каталог .cline/skills содержит только навыки ролей")
def cline_skills_contain_only_role_skills(workspace: Path) -> None:
    agent_settings = get_agent_settings(settings.builder)
    roles = YamlRolesRepository(settings.agents_dir).get_roles()
    expected_names = build_cline_role_skill_names(roles)
    entry_names = read_directory_names(agent_settings.skills_dir(workspace))
    assert entry_names == expected_names
