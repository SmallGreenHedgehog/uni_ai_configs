from entities import Role
from tests.acceptance.bindings.build.builders.codex.support.expectations.roles import build_codex_prompt


def build_codex_agent_sections(roles: list[Role]) -> dict[str, dict]:
    sections = {
        role.slug: {
            "description": build_codex_rendered_description(role),
            "prompt": build_codex_prompt(role),
        }
        for role in roles
    }
    return sections


def build_codex_rendered_description(role: Role) -> str:
    escaped = role.description.replace("\\", "\\\\").replace('"', '\\"')
    description = f'"{escaped}"'
    return description
