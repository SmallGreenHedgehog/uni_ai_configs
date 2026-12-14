from application.build.builders.interfaces.ignore import IgnoreBuilder
from entities import IgnoreEntry


class ClaudeAgentIgnoreBuilder(IgnoreBuilder):
    def build(self, entries: list[IgnoreEntry]) -> None:
        content = "".join(f"{entry.pattern}\n" for entry in entries)
        (self._root_dir / ".claudeignore").write_text(content, encoding="utf-8")
