import shutil
from pathlib import Path

from pydantic import BaseModel

from tests.acceptance.bindings.common.support.clients.file import MarkdownFileClient


class Skill(BaseModel):
    name: str
    description: str
    body: str


def read_source_skills(agents_dir: Path, markdown_file_client: MarkdownFileClient) -> list[Skill]:
    skills_dir = agents_dir / "skills"
    skills: list[Skill] = []
    if skills_dir.is_dir():
        for path in sorted(skills_dir.glob("*.md")):
            document = markdown_file_client.read_document(path)
            skill = Skill(
                name=document.get("name", ""),
                description=document.get("description", ""),
                body=document.get("body", ""),
            )
            skills.append(skill)
    return skills


def write_source_skills(
    agents_dir: Path,
    skills: list[Skill],
    markdown_file_client: MarkdownFileClient,
) -> None:
    for skill in skills:
        write_source_skill(agents_dir, skill, markdown_file_client)


def write_source_skill(
    agents_dir: Path,
    skill: Skill,
    markdown_file_client: MarkdownFileClient,
) -> None:
    path = agents_dir / "skills" / f"{skill.name}.md"
    metadata = {"name": skill.name, "description": skill.description}
    markdown_file_client.write_document(path, metadata, skill.body)


def replace_source_skills(
    agents_dir: Path,
    skills: list[Skill],
    markdown_file_client: MarkdownFileClient,
) -> None:
    remove_source_skills(agents_dir)
    write_source_skills(agents_dir, skills, markdown_file_client)


def remove_source_skills(agents_dir: Path) -> None:
    shutil.rmtree(agents_dir / "skills", ignore_errors=True)
