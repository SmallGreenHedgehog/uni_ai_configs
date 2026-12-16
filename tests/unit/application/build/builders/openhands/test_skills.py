from pathlib import Path

from application.build.builders.openhands.skills import OpenHandsSkillsBuilder
from entities import Skill


def test_build_creates_skill_directory_and_file(tmp_path: Path) -> None:
    skill = Skill(name="code-review", description="Reviews code changes", body="Body")

    OpenHandsSkillsBuilder(tmp_path).build([skill])

    skill_file = tmp_path / ".agents" / "skills" / "code-review" / "SKILL.md"
    assert skill_file.is_file()


def test_build_does_not_create_skills_dir_for_empty_skills(tmp_path: Path) -> None:
    OpenHandsSkillsBuilder(tmp_path).build([])

    assert not (tmp_path / ".agents" / "skills").exists()
