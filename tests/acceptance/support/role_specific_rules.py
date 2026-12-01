from enum import Enum
from typing import Self

import pytest

from infrastructure.settings import settings


class RoleSpecificRulesMode(Enum):
    MERGE = "merge"
    SKIP = "skip"

    @classmethod
    def from_feature_name(cls, feature_name: str) -> Self:
        normalized = feature_name.strip()
        merge_names = {"объединение с общими правилами", "объединения с общими правилами"}
        skip_names = {"пропуск правил уровня роли", "пропуска правил уровня роли"}
        if normalized in merge_names:
            mode = cls.MERGE
        elif normalized in skip_names:
            mode = cls.SKIP
        else:
            raise ValueError(f'Unknown role-specific rules mode "{feature_name}"')
        return mode


class RoleSpecificRulesOutcome(Enum):
    INCLUDED = "included"
    ABSENT = "absent"

    @classmethod
    def from_feature_text(cls, feature_text: str) -> Self:
        normalized = feature_text.strip()
        included_texts = {"правила уровня роли содержатся вместе с общими правилами"}
        absent_texts = {
            "правила уровня роли отсутствуют в результате сборки",
            "правила уровня роли отсутствуют",
        }
        if normalized in included_texts:
            outcome = cls.INCLUDED
        elif normalized in absent_texts:
            outcome = cls.ABSENT
        else:
            raise ValueError(f'Unknown role-specific rules outcome "{feature_text}"')
        return outcome


def resolve_builder_name(feature_name: str) -> str:
    builder_names = {
        "Claude Agent": "ClaudeAgent",
        "Codex": "Codex",
        "Cline": "Cline",
        "OpenHands": "OpenHands",
        "Zoo Code": "ZooCode",
    }
    builder_name = builder_names.get(feature_name.strip())
    if builder_name is None:
        raise ValueError(f'Unknown builder "{feature_name}"')
    return builder_name


def apply_config_mode(monkeypatch: pytest.MonkeyPatch, mode: RoleSpecificRulesMode) -> None:
    monkeypatch.setattr(settings, "role_specific_rules_merge_mode", mode.value)


def reset_config_mode(monkeypatch: pytest.MonkeyPatch) -> str | None:
    model_fields = type(settings).model_fields
    field = model_fields.get("role_specific_rules_merge_mode")
    applied_default: str | None = None
    if field is not None:
        applied_default = field.default
        monkeypatch.setattr(settings, "role_specific_rules_merge_mode", applied_default)
    return applied_default
