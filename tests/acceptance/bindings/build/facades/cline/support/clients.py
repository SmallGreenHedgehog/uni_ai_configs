import re
from pathlib import Path

import yaml

from tests.acceptance.bindings.common.support.clients.file import FileClient


class ClineSkillFileClient(FileClient[dict]):
    def read_metadata(self, path: Path) -> dict:
        content = path.read_text(encoding="utf-8")
        metadata, _ = self.__parse(content)
        return metadata

    def _load_content(self, content: str) -> dict:
        metadata, body = self.__parse(content)
        agent = {
            "name": metadata["name"],
            "description": metadata["description"],
            "body": body,
        }
        return agent

    def __parse(self, content: str) -> tuple[dict, str]:
        frontmatter, body = self.__split_document(content)
        metadata = yaml.safe_load(frontmatter) or {}
        return metadata, body

    @staticmethod
    def __split_document(content: str) -> tuple[str, str]:
        parts = re.split(r"^---[ \t]*$", content, maxsplit=2, flags=re.MULTILINE)
        frontmatter = parts[1].strip("\n")
        body = parts[2].strip("\n")
        return frontmatter, body

    def _dump_content(self, data: dict) -> str:
        frontmatter = yaml.safe_dump(
            {"name": data["name"], "description": data["description"]},
            sort_keys=False,
            allow_unicode=True,
        )
        content = f"---\n{frontmatter}---\n\n{data['body']}\n"
        return content
