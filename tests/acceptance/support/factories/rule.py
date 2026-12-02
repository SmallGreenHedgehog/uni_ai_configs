from polyfactory.factories.pydantic_factory import ModelFactory

from entities import Rule


class RuleFactory(ModelFactory[Rule]):
    __model__ = Rule

    filename = "alpha.md"
    content = "alpha rule\n"

    @classmethod
    def create_defaults(cls) -> list[Rule]:
        rules = [
            cls.build(),
            cls.build(filename="beta.md", content="beta rule\n"),
        ]
        return rules

    @classmethod
    def create_role_specific_defaults(cls, role_slugs: list[str]) -> dict[str, list[Rule]]:
        rules_by_slug = {
            slug: [cls.build(filename=f"role-{slug}.md", content=f"{slug} role rule\n")]
            for slug in role_slugs
        }
        return rules_by_slug
