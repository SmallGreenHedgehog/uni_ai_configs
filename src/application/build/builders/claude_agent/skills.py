from application.build.builders.base.skills import SkillsBuilder
from entities import Skill
from utils.filesystem.skills import replace_skill_files


class ClaudeAgentSkillsBuilder(SkillsBuilder):
    def build(self, skills: list[Skill]) -> None:
        replace_skill_files(skills, self._root_dir / ".claude" / "skills")
