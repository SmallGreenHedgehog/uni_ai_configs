from application.build.builders.interfaces.roles import RoleBuilder
from entities import Role


class CodexRolesBuilder(RoleBuilder):
    def build(self, roles: list[Role]) -> None:
        config_dir = self._root_dir / ".codex"
        config_dir.mkdir(parents=True, exist_ok=True)
        rendered_agents: list[str] = []
        for role in roles:
            description = role.description.replace("\\", "\\\\").replace('"', '\\"')
            prompt = role.role_body.replace("\\", "\\\\")
            rendered_agents.extend(
                [
                    f"[agents.{role.slug}]",
                    f'description = "{description}"',
                    f'prompt = """{prompt}"""',
                    "",
                ]
            )
        content = "\n".join(rendered_agents) + "\n"
        (config_dir / "config.toml").write_text(content, encoding="utf-8")
