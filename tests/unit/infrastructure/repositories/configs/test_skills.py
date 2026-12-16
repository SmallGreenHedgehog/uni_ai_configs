from pathlib import Path

import pytest

from infrastructure.repositories import MarkdownSkillsRepository


def _write_skill(path: Path, name: str, description: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\nname: {name}\ndescription: {description}\n---\n\n{body}\n",
        encoding="utf-8",
    )


def test_get_skills_reads_files_in_alphabetical_order(tmp_path: Path) -> None:
    _write_skill(tmp_path / "skills" / "b-skill.md", "b-skill", "B skill", "Body B")
    _write_skill(tmp_path / "skills" / "a-skill.md", "a-skill", "A skill", "Body A")
    repository = MarkdownSkillsRepository(tmp_path)

    skills = repository.get_skills()

    assert [skill.name for skill in skills] == ["a-skill", "b-skill"]
    assert skills[0].description == "A skill"
    assert skills[0].body == "Body A"


def test_get_skills_returns_empty_list_when_directory_missing(tmp_path: Path) -> None:
    repository = MarkdownSkillsRepository(tmp_path)

    skills = repository.get_skills()

    assert skills == []


def test_get_skills_raises_validation_error_when_name_differs(tmp_path: Path) -> None:
    _write_skill(tmp_path / "skills" / "actual.md", "different", "Description", "Body")
    repository = MarkdownSkillsRepository(tmp_path)

    with pytest.raises(ValueError):
        repository.get_skills()
