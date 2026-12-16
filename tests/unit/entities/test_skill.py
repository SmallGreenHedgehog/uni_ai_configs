import pytest
from pydantic import ValidationError

from entities import Skill


def test_skill_creates_with_required_fields() -> None:
    skill = Skill(name="code-review", description="Reviews code changes", body="Body")

    assert skill.name == "code-review"
    assert skill.description == "Reviews code changes"
    assert skill.body == "Body"


def test_skill_rejects_missing_name() -> None:
    with pytest.raises(ValidationError):
        Skill(description="Reviews code changes", body="Body")
