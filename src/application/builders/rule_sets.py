from dataclasses import dataclass

from entities import Rule


@dataclass(frozen=True)
class RuleSets:
    general: list[Rule]
    role_specific: dict[str, list[Rule]]
    resolved: list[Rule]
