from pathlib import Path

from application.build.builders.zoocode.skills import ZooCodeSkillsBuilder
from entities import Skill


def test_build_creates_skill_directory_and_file(tmp_path: Path) -> None:
    skill = Skill(name="code-review", description="Reviews code changes", body="Body")

    ZooCodeSkillsBuilder(tmp_path).build([skill])

    skill_file = tmp_path / ".roo" / "skills" / "code-review" / "SKILL.md"
    assert skill_file.is_file()


def test_build_replaces_obsolete_skill_directory(tmp_path: Path) -> None:
    skills_dir = tmp_path / ".roo" / "skills"
    (skills_dir / "obsolete-skill").mkdir(parents=True)
    (skills_dir / "obsolete-skill" / "SKILL.md").write_text("obsolete", encoding="utf-8")
    skill = Skill(name="code-review", description="Reviews code changes", body="Body")

    ZooCodeSkillsBuilder(tmp_path).build([skill])

    assert not (skills_dir / "obsolete-skill").exists()
    assert (skills_dir / "code-review" / "SKILL.md").is_file()


def test_build_quotes_description_when_needed(tmp_path: Path) -> None:
    skill = Skill(name="code-review", description="a: b", body="Body")

    ZooCodeSkillsBuilder(tmp_path).build([skill])

    content = (tmp_path / ".roo" / "skills" / "code-review" / "SKILL.md").read_text(encoding="utf-8")
    assert 'description: "a: b"' in content


def test_build_does_not_create_skills_dir_for_empty_skills(tmp_path: Path) -> None:
    ZooCodeSkillsBuilder(tmp_path).build([])

    assert not (tmp_path / ".roo" / "skills").exists()
