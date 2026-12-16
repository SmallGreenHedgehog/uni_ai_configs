from pathlib import Path

from entities import Skill
from utils.filesystem.directories import replace_dir
from utils.markdown.frontmatter import render_markdown_frontmatter


def write_skill_files(skills: list[Skill], skills_dir: Path) -> None:
    for skill in skills:
        skill_dir = skills_dir / skill.name
        skill_dir.mkdir(parents=True, exist_ok=True)
        content = render_markdown_frontmatter(skill.name, skill.description) + skill.body + "\n"
        (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")


def replace_skill_files(skills: list[Skill], skills_dir: Path) -> None:
    if skills:
        replace_dir(skills_dir)
        write_skill_files(skills, skills_dir)
