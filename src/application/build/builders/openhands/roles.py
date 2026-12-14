from application.build.builders.interfaces.roles import RoleBuilder
from entities import Role
from utils.filesystem.directories import replace_dir
from utils.yaml.values import quote_value_if_needed


class OpenHandsRolesBuilder(RoleBuilder):
    __full_permission_tool_names = ("terminal", "file_editor", "task_tracker")

    def build(self, roles: list[Role]) -> None:
        agents_dir = self._root_dir / ".openhands" / "agents"
        replace_dir(agents_dir)
        for role in roles:
            tool_lines = [f"  - {tool_name}" for tool_name in self.__full_permission_tool_names]
            frontmatter = [
                "---",
                f"name: {role.slug}",
                f"description: {quote_value_if_needed(role.description)}",
                "tools:",
                *tool_lines,
                "---",
                "",
            ]
            content = "\n".join(frontmatter) + role.role_body + "\n"
            (agents_dir / f"{role.slug}.md").write_text(content, encoding="utf-8")
