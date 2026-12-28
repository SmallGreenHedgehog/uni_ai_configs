from pathlib import Path

from entities import IgnoreEntry, Role, Rule
from tests.acceptance.bindings.common.support.agent_settings import AgentBuildSettings
from tests.acceptance.bindings.common.support.clients.file import IgnoreFileClient, MarkdownFileClient, YamlFileClient


def write_source_config(
    agents_dir: Path,
    roles: list[Role],
    rules: list[Rule],
    ignore_entries: list[IgnoreEntry],
    yaml_file_client: YamlFileClient,
    markdown_file_client: MarkdownFileClient,
    ignore_file_client: IgnoreFileClient,
) -> None:
    roles_data = {"roles": [role.model_dump(by_alias=True) for role in roles]}
    yaml_file_client.write(agents_dir / "roles.yaml", roles_data)
    for rule in rules:
        markdown_file_client.write(agents_dir / "rules" / rule.filename, rule.content)
    ignore_patterns = [entry.pattern for entry in ignore_entries]
    ignore_file_client.write(agents_dir / "ignore", ignore_patterns)


def read_build_files(root: Path) -> dict[str, bytes]:
    inputs = {root / "source_formats.yaml", root / "source_formats.yaml.template"}
    files = {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and path not in inputs
    }
    return files


def write_control_files(root: Path, agent: AgentBuildSettings, skill_name: str) -> None:
    ignore = agent.ignore_file_path(root)
    skill = agent.skills_dir(root) / skill_name / "SKILL.md"
    ignore.parent.mkdir(parents=True, exist_ok=True)
    skill.parent.mkdir(parents=True, exist_ok=True)
    ignore.write_bytes(b'{"control": true}\n')
    skill.write_bytes(b"control skill\r\n")
