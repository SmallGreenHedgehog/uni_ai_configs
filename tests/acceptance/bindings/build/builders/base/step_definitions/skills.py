from pathlib import Path

from pytest_bdd import given, parsers, then

from infrastructure.settings import settings
from tests.acceptance.bindings.build.builders.base.support.expectations.skills import (
    build_skill_directory_entries,
    build_skill_file_path,
    build_skill_frontmatter_fields,
    extract_skill_description,
    extract_skill_names,
    find_missing_names,
)
from tests.acceptance.bindings.common.support.agent_settings import get_agent_settings
from tests.acceptance.bindings.common.support.factories import SkillFactory
from tests.acceptance.bindings.common.support.skills_source import (
    Skill,
    read_source_skills,
    remove_source_skills,
    replace_source_skills,
    write_source_skills,
)
from tests.utils.filesystem import read_directory_names, read_subdirectory_names


@given("исходная конфигурация агентов содержит скилы")
def source_config_contains_skills(default_skills: list[Skill], markdown_file_client) -> None:
    write_source_skills(settings.agents_dir, default_skills, markdown_file_client)


@given("исходная конфигурация агентов не содержит скилов")
def source_config_lacks_skills() -> None:
    remove_source_skills(settings.agents_dir)


@given(parsers.parse("каталог {skills_dir} содержит устаревший подкаталог с именем скила"))
def skills_dir_contains_obsolete_skill(skills_dir: str, workspace: Path, markdown_file_client) -> None:
    obsolete_skill = SkillFactory.build(
        name="obsolete-skill",
        description="Obsolete skill",
        body="Obsolete instructions",
    )
    path = workspace / skills_dir / obsolete_skill.name / "SKILL.md"
    metadata = {"name": obsolete_skill.name, "description": obsolete_skill.description}
    markdown_file_client.write_document(path, metadata, obsolete_skill.body)


@given(parsers.parse("скил с description {raw}"))
def skill_with_description(raw: str, markdown_file_client) -> None:
    skill = SkillFactory.build(description=raw)
    replace_source_skills(settings.agents_dir, [skill], markdown_file_client)


@then(parsers.parse("каталог {skills_dir} содержит подкаталог с именем каждого исходного скила"))
def skills_dir_contains_each_source_skill(
    skills_dir: str,
    workspace: Path,
    markdown_file_client,
) -> None:
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    expected_names = extract_skill_names(source_skills)
    subdirectory_names = read_subdirectory_names(workspace / skills_dir)
    missing_names = find_missing_names(subdirectory_names, expected_names)
    assert missing_names == []


@then(parsers.parse("для каждого исходного скила файл существует по пути {skills_dir}/<имя скила>/SKILL.md"))
def source_skill_files_exist(skills_dir: str, workspace: Path, markdown_file_client) -> None:
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    directory = workspace / skills_dir
    missing_names = [
        skill.name
        for skill in source_skills
        if not (directory / build_skill_file_path(skill)).is_file()
    ]
    assert missing_names == []


@then(parsers.parse("каждый подкаталог с именем скила в {skills_dir} содержит только файл SKILL.md"))
def source_skill_directories_contain_only_skill_file(
    skills_dir: str,
    workspace: Path,
    markdown_file_client,
) -> None:
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    expected_entries = build_skill_directory_entries()
    directory = workspace / skills_dir
    mismatched_entries: dict[str, list[str]] = {}
    for skill in source_skills:
        entry_names = read_directory_names(directory / skill.name)
        if entry_names != expected_entries:
            mismatched_entries[skill.name] = entry_names
    assert mismatched_entries == {}


@then("для каждого исходного скила файл SKILL.md содержит frontmatter с полями name и description")
def source_skill_frontmatter_has_fields(workspace: Path, markdown_file_client) -> None:
    agent_settings = get_agent_settings(settings.builder)
    skills_dir = agent_settings.skills_dir(workspace)
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    expected_fields = build_skill_frontmatter_fields()
    missing_fields: dict[str, list[str]] = {}
    for skill in source_skills:
        document = markdown_file_client.read_document(skills_dir / build_skill_file_path(skill))
        absent_fields = [field for field in expected_fields if field not in document]
        if absent_fields:
            missing_fields[skill.name] = absent_fields
    assert missing_fields == {}


@then("для каждого исходного скила значение поля name равно имени этого скила")
def source_skill_names_match(workspace: Path, markdown_file_client) -> None:
    agent_settings = get_agent_settings(settings.builder)
    skills_dir = agent_settings.skills_dir(workspace)
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    mismatched_names: list[str] = []
    for skill in source_skills:
        document = markdown_file_client.read_document(skills_dir / build_skill_file_path(skill))
        if document.get("name") != skill.name:
            mismatched_names.append(skill.name)
    assert mismatched_names == []


@then("для каждого исходного скила значение поля description равно описанию этого скила")
def source_skill_descriptions_match(workspace: Path, markdown_file_client) -> None:
    agent_settings = get_agent_settings(settings.builder)
    skills_dir = agent_settings.skills_dir(workspace)
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    mismatched_names: list[str] = []
    for skill in source_skills:
        document = markdown_file_client.read_document(skills_dir / build_skill_file_path(skill))
        if document.get("description") != skill.description:
            mismatched_names.append(skill.name)
    assert mismatched_names == []


@then("для каждого исходного скила тело файла SKILL.md совпадает с телом этого скила")
def source_skill_bodies_match(workspace: Path, markdown_file_client) -> None:
    agent_settings = get_agent_settings(settings.builder)
    skills_dir = agent_settings.skills_dir(workspace)
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    mismatched_names: list[str] = []
    for skill in source_skills:
        document = markdown_file_client.read_document(skills_dir / build_skill_file_path(skill))
        if document.get("body") != skill.body:
            mismatched_names.append(skill.name)
    assert mismatched_names == []


@then(parsers.parse("каталог {skills_dir} содержит только подкаталоги с именами исходных скилов"))
def skills_dir_contains_only_source_skills(
    skills_dir: str,
    workspace: Path,
    markdown_file_client,
) -> None:
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    expected_names = extract_skill_names(source_skills)
    directory = workspace / skills_dir
    entry_names = read_directory_names(directory)
    subdirectory_names = read_subdirectory_names(directory)
    assert entry_names == expected_names
    assert subdirectory_names == expected_names


@then(parsers.parse("итоговое поле description скила равно {rendered}"))
def skill_description_matches_rendered(
    rendered: str,
    workspace: Path,
    markdown_file_client,
) -> None:
    agent_settings = get_agent_settings(settings.builder)
    skills_dir = agent_settings.skills_dir(workspace)
    source_skills = read_source_skills(settings.agents_dir, markdown_file_client)
    assert len(source_skills) == 1
    skill = source_skills[0]
    content = markdown_file_client.read(skills_dir / build_skill_file_path(skill))
    value = extract_skill_description(content)
    assert value == rendered


@then(parsers.parse("каталог {skills_dir} отсутствует"))
def skills_dir_absent(skills_dir: str, workspace: Path) -> None:
    assert not (workspace / skills_dir).exists()
