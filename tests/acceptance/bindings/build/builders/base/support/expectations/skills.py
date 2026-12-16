from tests.acceptance.bindings.common.support.skills_source import Skill


def extract_skill_names(skills: list[Skill]) -> list[str]:
    names = sorted(skill.name for skill in skills)
    return names


def build_skill_file_path(skill: Skill) -> str:
    path = f"{skill.name}/SKILL.md"
    return path


def build_skill_directory_entries() -> list[str]:
    entries = ["SKILL.md"]
    return entries


def build_skill_frontmatter_fields() -> list[str]:
    fields = ["name", "description"]
    return fields


def extract_skill_description(content: str) -> str:
    description = ""
    for line in content.splitlines():
        if line.startswith("description: "):
            description = line[len("description: ") :]
            break
    return description


def find_missing_names(available_names: list[str], expected_names: list[str]) -> list[str]:
    missing_names = [name for name in expected_names if name not in available_names]
    return missing_names
