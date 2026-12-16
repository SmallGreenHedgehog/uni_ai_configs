from pathlib import Path

from application.build.builders.base.skills import NullSkillsBuilder
from entities import Skill


def test_null_skills_builder_does_nothing(tmp_path: Path) -> None:
    skill = Skill(name="code-review", description="Reviews code changes", body="Body")

    NullSkillsBuilder(tmp_path).build([skill])

    assert list(tmp_path.iterdir()) == []
