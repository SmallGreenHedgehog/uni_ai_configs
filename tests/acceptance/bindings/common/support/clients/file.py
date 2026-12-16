import json
import re
from abc import ABC, abstractmethod
from pathlib import Path

import yaml


class FileClient[T](ABC):
    def read(self, path: Path) -> T:
        content = path.read_text(encoding="utf-8")
        result = self._load_content(content)
        return result

    @abstractmethod
    def _load_content(self, content: str) -> T: ...

    def write(self, path: Path, data: T) -> None:
        content = self._dump_content(data)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @abstractmethod
    def _dump_content(self, data: T) -> str: ...


class MarkdownFileClient(FileClient[str]):
    def read_document(self, path: Path) -> dict:
        content = path.read_text(encoding="utf-8")
        metadata, body = self.__split_document(content)
        document = {**metadata, "body": body}
        return document

    @staticmethod
    def __split_document(content: str) -> tuple[dict, str]:
        parts = re.split(r"^---[ \t]*$", content, maxsplit=2, flags=re.MULTILINE)
        frontmatter = parts[1].strip("\n") if len(parts) > 1 else ""
        metadata = yaml.safe_load(frontmatter) or {}
        body = parts[2].strip("\n") if len(parts) > 2 else ""
        document = (metadata, body)
        return document

    def write_document(self, path: Path, metadata: dict, body: str) -> None:
        content = self.__build_document(metadata, body)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @staticmethod
    def __build_document(metadata: dict, body: str) -> str:
        frontmatter = yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True)
        content = f"---\n{frontmatter}---\n\n{body}\n"
        return content

    def _load_content(self, content: str) -> str:
        markdown = content
        return markdown

    def _dump_content(self, data: str) -> str:
        content = data
        return content


class IgnoreFileClient(FileClient[list[str]]):
    def _load_content(self, content: str) -> list[str]:
        patterns = [line for line in content.splitlines() if line]
        return patterns

    def _dump_content(self, data: list[str]) -> str:
        content = "\n".join(data) + "\n"
        return content


class YamlFileClient(FileClient[dict]):
    def _load_content(self, content: str) -> dict:
        data = yaml.safe_load(content)
        return data

    def _dump_content(self, data: dict) -> str:
        content = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
        return content


class JsonFileClient(FileClient[dict]):
    def _load_content(self, content: str) -> dict:
        data = json.loads(content)
        return data

    def _dump_content(self, data: dict) -> str:
        content = json.dumps(data, indent=2)
        return content
