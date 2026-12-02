from pydantic import BaseModel

from entities.rule import Rule


class RuleSets(BaseModel):
    general: list[Rule]
    role_specific: dict[str, list[Rule]]
    resolved: list[Rule]
