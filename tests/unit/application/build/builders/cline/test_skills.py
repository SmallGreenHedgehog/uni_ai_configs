from pathlib import Path

from application.build.builders.cline.skills import ClineSkillsBuilder
from entities import Skill


def test_build_writes_skills_without_removing_role_directories(tmp_path: Path) -> None:
    skills_dir = tmp_path / ".cline" / "skills"
    role_dir = skills_dir / "01-architect"
    role_dir.mkdir(parents=True)
    (role_dir / "SKILL.md").write_text("role", encoding="utf-8")
    skill = Skill(name="code-review", description="Reviews code changes", body="Body")

    ClineSkillsBuilder(tmp_path).build([skill])

    assert (role_dir / "SKILL.md").is_file()
    assert (skills_dir / "code-review" / "SKILL.md").is_file()


def test_build_does_not_touch_existing_directories_for_empty_skills(tmp_path: Path) -> None:
    skills_dir = tmp_path / ".cline" / "skills"
    role_dir = skills_dir / "01-architect"
    role_dir.mkdir(parents=True)
    (role_dir / "SKILL.md").write_text("role", encoding="utf-8")

    ClineSkillsBuilder(tmp_path).build([])

    assert (role_dir / "SKILL.md").is_file()
