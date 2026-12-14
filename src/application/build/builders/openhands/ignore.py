import json

from application.build.builders.interfaces.ignore import IgnoreBuilder
from entities import IgnoreEntry


class OpenHandsIgnoreBuilder(IgnoreBuilder):
    def build(self, entries: list[IgnoreEntry]) -> None:
        patterns = [entry.pattern for entry in entries]
        patterns_literal = json.dumps(patterns)
        command_parts = [
            "python3 -c '",
            "import json,sys;",
            "event=json.load(sys.stdin);",
            'data=event.get("tool_input") or {};',
            f"patterns={patterns_literal};",
            "text=json.dumps(data);",
            "denied=[p for p in patterns if p in text];",
            'print(json.dumps({"decision":"deny","reason":'
            '"ignored path: "+",".join(denied)} if denied else '
            '{"decision":"allow"}));',
            "'",
        ]
        command = "".join(command_parts)
        hooks = {
            "pre_tool_use": [
                {
                    "matcher": "*",
                    "hooks": [
                        {
                            "type": "command",
                            "command": command,
                        }
                    ],
                }
            ]
        }
        content = json.dumps(hooks, indent=2) + "\n"
        hooks_path = self._root_dir / ".openhands" / "hooks.json"
        hooks_path.parent.mkdir(parents=True, exist_ok=True)
        hooks_path.write_text(content, encoding="utf-8")
