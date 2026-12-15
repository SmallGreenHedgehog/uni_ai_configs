from tests.acceptance.bindings.common.support.clients.file import FileClient


class CodexConfigFileClient(FileClient[list[dict]]):
    def _load_content(self, content: str) -> list[dict]:
        agents = []
        current = None
        prompt_lines = None
        for line in content.splitlines():
            if line.startswith("[agents."):
                current = {"slug": line[len("[agents.") :].rstrip("]"), "description": "", "prompt": ""}
                agents.append(current)
            elif current is not None and line.startswith("description = "):
                current["description"] = line[len("description = ") :]
            elif current is not None and line.startswith('prompt = """'):
                prompt_lines = [line[len('prompt = """') :]]
            elif prompt_lines is not None:
                if line.endswith('"""'):
                    prompt_lines.append(line[:-3])
                    current["prompt"] = "\n".join(prompt_lines)
                    prompt_lines = None
                else:
                    prompt_lines.append(line)
        return agents

    def _dump_content(self, data: list[dict]) -> str:
        sections = []
        for agent in data:
            sections.append(f"[agents.{agent['slug']}]")
            sections.append(f"description = {agent['description']}")
            sections.append(f'prompt = """{agent["prompt"]}"""')
            sections.append("")
        content = "\n".join(sections) + "\n"
        return content
