from application.build.builders.interfaces.roles import RoleBuilder
from entities import Role
from utils.filesystem.directories import replace_dir
from utils.markdown.frontmatter import render_markdown_frontmatter
from utils.strings import render_numbered_name


class ClineRolesBuilder(RoleBuilder):
    def build(self, roles: list[Role]) -> None:
        skills_dir = self._root_dir / ".cline" / "skills"
        replace_dir(skills_dir)
        for index, role in enumerate(roles, start=1):
            skill_name = render_numbered_name(role.slug, index)
            skill_dir = skills_dir / skill_name
            skill_dir.mkdir()
            content = render_markdown_frontmatter(skill_name, role.description) + role.role_body + "\n"
            (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")
