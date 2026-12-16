from polyfactory.factories.pydantic_factory import ModelFactory

from tests.acceptance.bindings.common.support.skills_source import Skill


class SkillFactory(ModelFactory[Skill]):
    __model__ = Skill

    name = "code-review"
    description = "Reviews code changes"
    body = "Review the changes\n\nReport the findings"

    @classmethod
    def create_defaults(cls) -> list[Skill]:
        skills = [
            cls.build(),
            cls.build(
                name="release-notes",
                description="Prepares release notes",
                body="Collect the changes\n\nWrite the notes",
            ),
        ]
        return skills
