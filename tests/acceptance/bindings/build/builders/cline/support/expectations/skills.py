from entities import Role
from tests.acceptance.bindings.build.builders.cline.support.expectations.roles import (
    build_cline_skill_name,
)


def build_cline_role_skill_names(roles: list[Role]) -> list[str]:
    names = [build_cline_skill_name(role, index) for index, role in enumerate(roles, start=1)]
    return names


def build_cline_skill_directory_names(roles: list[Role], source_skill_names: list[str]) -> list[str]:
    role_skill_names = build_cline_role_skill_names(roles)
    names = sorted(set(role_skill_names).union(source_skill_names))
    return names
