from application.build.builders.interfaces.roles import RoleBuilder
from entities import Role
from utils.filesystem.directories import replace_dir
from utils.markdown.frontmatter import render_markdown_frontmatter
from utils.strings import render_numbered_name


class ClaudeAgentRolesBuilder(RoleBuilder):
    def build(self, roles: list[Role]) -> None:
        agents_dir = self._root_dir / ".claude" / "agents"
        replace_dir(agents_dir)
        for index, role in enumerate(roles, start=1):
            agent_name = render_numbered_name(role.slug, index)
            content = render_markdown_frontmatter(agent_name, role.description) + role.role_body + "\n"
            (agents_dir / f"{agent_name}.md").write_text(content, encoding="utf-8")
