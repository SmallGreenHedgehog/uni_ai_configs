import yaml

from tests.acceptance.bindings.common.support.clients.file import FileClient


class OpenHandsSubagentFileClient(FileClient[dict]):
    def _load_content(self, content: str) -> dict:
        frontmatter, body = self.__split_document(content)
        metadata = yaml.safe_load(frontmatter)
        subagent = {
            "name": metadata["name"],
            "description": metadata["description"],
            "tools": metadata.get("tools"),
            "body": body,
        }
        return subagent

    @staticmethod
    def __split_document(content: str) -> tuple[str, str]:
        parts = content.split("---", 2)
        frontmatter = parts[1].strip("\n")
        body = parts[2].strip("\n")
        return frontmatter, body

    def _dump_content(self, data: dict) -> str:
        frontmatter_data = {"name": data["name"], "description": data["description"]}
        tools = data.get("tools")
        if tools is not None:
            frontmatter_data["tools"] = tools
        frontmatter = yaml.safe_dump(
            frontmatter_data,
            sort_keys=False,
            allow_unicode=True,
        )
        content = f"---\n{frontmatter}---\n\n{data['body']}\n"
        return content
