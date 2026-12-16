from pathlib import Path

from application.contracts.repositories import SkillsRepository
from entities import Skill
from utils.markdown.frontmatter import parse_markdown_frontmatter


class MarkdownSkillsRepository(SkillsRepository):
    def __init__(self, agents_dir: Path) -> None:
        self.__skills_dir = agents_dir / "skills"

    def get_skills(self) -> list[Skill]:
        skills: list[Skill] = []
        if self.__skills_dir.is_dir():
            for path in sorted(self.__skills_dir.glob("*.md")):
                skills.append(self.__read_skill(path))
        return skills

    @staticmethod
    def __read_skill(path: Path) -> Skill:
        metadata, body = parse_markdown_frontmatter(path.read_text(encoding="utf-8"))
        skill = Skill(
            name=metadata.get("name", ""),
            description=metadata.get("description", ""),
            body=body,
        )
        if skill.name != path.stem:
            raise ValueError(f"Skill name {skill.name!r} does not match file {path.name!r}")
        return skill
