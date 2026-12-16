from application.build.builders.base.skills import SkillsBuilder
from entities import Skill
from utils.filesystem.skills import write_skill_files


class ClineSkillsBuilder(SkillsBuilder):
    def build(self, skills: list[Skill]) -> None:
        write_skill_files(skills, self._root_dir / ".cline" / "skills")
