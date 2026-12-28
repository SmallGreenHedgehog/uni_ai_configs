import os
from collections.abc import Callable
from importlib.util import find_spec
from pathlib import Path

import pytest

from entities import IgnoreEntry, Role, Rule
from infrastructure.settings import Settings, settings
from tests.acceptance.bindings.common.support.clients.file import IgnoreFileClient, MarkdownFileClient, YamlFileClient
from tests.acceptance.bindings.common.support.clients.source_config import write_source_config
from tests.acceptance.bindings.common.support.context import ScenarioState


@pytest.fixture
def source_config_dir(
    default_roles: list[Role],
    default_rules: list[Rule],
    default_ignore_entries: list[IgnoreEntry],
    yaml_file_client: YamlFileClient,
    markdown_file_client: MarkdownFileClient,
    ignore_file_client: IgnoreFileClient,
) -> Path:
    agents_dir = settings.agents_dir
    write_source_config(
        agents_dir,
        default_roles,
        default_rules,
        default_ignore_entries,
        yaml_file_client,
        markdown_file_client,
        ignore_file_client,
    )
    return agents_dir


@pytest.fixture
def source_format_registry() -> dict[str, dict[str, str]]:
    registry = {
        "uni-zoo-role-dirs": {
            "roles_repository": "infrastructure.repositories.configs.roles.YamlRolesRepository",
            "rules_repository": "infrastructure.repositories.configs.rules.MarkdownRulesRepository",
            "ignore_repository": "infrastructure.repositories.configs.ignore.TextIgnoreRepository",
            "skills_repository": "infrastructure.repositories.configs.skills.MarkdownSkillsRepository",
            "mcp_config_repository": "infrastructure.repositories.configs.mcp.JsonMCPConfigRepository",
        },
    }
    return registry


@pytest.fixture
def control_registry_path(
    workspace: Path,
    source_format_registry: dict[str, dict[str, str]],
    yaml_file_client: YamlFileClient,
    monkeypatch: pytest.MonkeyPatch,
) -> Path:
    path = workspace / "resources" / "source_formats.yaml"
    yaml_file_client.write(path, source_format_registry)
    module = "infrastructure.repositories.source_formats"
    if find_spec(module) is not None:
        monkeypatch.setattr(f"{module}.SOURCE_FORMATS_PATH", path)
    return path


@pytest.fixture
def build_root(workspace: Path) -> Path:
    root = workspace / "build"
    root.mkdir()
    return root


@pytest.fixture
def first_build_root(workspace: Path) -> Path:
    root = workspace / "first-build"
    root.mkdir()
    return root


@pytest.fixture
def select_source_format(
    monkeypatch: pytest.MonkeyPatch, scenario_state: ScenarioState
) -> Callable[[Path, str | None], None]:
    def select(root: Path, source_format: str | None) -> None:
        environment = {"UNI_BUILDER": settings.builder, "UNI_AGENTS_PATH": str(settings.agents_dir)}
        if source_format is not None:
            environment["UNI_SOURCE_FORMAT"] = source_format
        monkeypatch.chdir(root)
        monkeypatch.setattr(os, "environ", environment)
        loaded = Settings(_env_file=None, _secrets_dir=None)
        scenario_state.loaded_source_format = getattr(loaded, "source_format", None)
        for field, value in loaded:
            monkeypatch.setattr(settings, field, value)

    return select


@pytest.fixture
def previous_build_files() -> dict[str, bytes]:
    ignore = b".env\n.venv\n"
    agents = b"alpha rule\n\nbeta rule\n\narchitect role rule\n\nreviewer role rule\n"
    architect = b"You plan systems\n\nWhen planning\n\nLine one\n\nLine two"
    reviewer = b"You review code\n\nWhen reviewing\n\nReview carefully"
    architect_md = b"---\nname: 01-architect\ndescription: Plans the architecture\n---\n" + architect + b"\n"
    reviewer_md = b"---\nname: 02-reviewer\ndescription: Reviews code\n---\n" + reviewer + b"\n"
    tools = b"tools:\n  - terminal\n  - file_editor\n  - task_tracker\n---\n"
    code_review = (
        b"---\nname: code-review\ndescription: Reviews code changes\n---\n"
        b"Review the changes\n\nReport the findings\n"
    )
    release_notes = (
        b"---\nname: release-notes\ndescription: Prepares release notes\n---\nCollect the changes\n\nWrite the notes\n"
    )
    docs_server = (
        b'{\n  "mcpServers": {\n    "docs": {\n      "command": "npx",\n      "args": [\n'
        b'        "-y",\n        "@modelcontextprotocol/server-docs"\n      ],\n'
        b'      "env": {\n        "DOCS_API_KEY": "local-token"\n      }'
    )
    fetch_server = (
        b'\n    },\n    "fetch": {\n      "command": "uvx",\n      "args": [\n        "mcp-server-fetch"\n      ],\n'
        b'      "env": {\n        "FETCH_TIMEOUT": "15"\n      }'
    )
    end_servers = b"\n    }\n  }\n}"
    zoo_servers = (
        docs_server + b',\n      "alwaysAllow": [\n        "search",\n        "fetch_page"\n      ],\n'
        b'      "disabled": false,\n      "timeout": 30'
        + fetch_server + b',\n      "alwaysAllow": [\n        "fetch"\n      ],\n'
        b'      "disabled": true,\n      "timeout": 60'
        + end_servers
    )
    outputs = {
        "ZooCode": {
            ".rooignore": ignore,
            ".roomodes": (
                b"customModes:\n  - slug: architect\n    name: Architect\n    description: Plans the architecture\n"
                b"    roleDefinition: You plan systems\n    whenToUse: When planning\n    customInstructions: |-\n"
                b"      Line one\n\n      Line two\n    groups:\n      - read\n    source: project\n"
                b"  - slug: reviewer\n    name: Reviewer\n    description: Reviews code\n"
                b"    roleDefinition: You review code\n    whenToUse: When reviewing\n    customInstructions: |-\n"
                b"      Review carefully\n    groups:\n      - read\n      - edit\n    source: project\n"
            ),
            ".roo/mcp.json": zoo_servers,
            ".roo/rules/alpha.md": b"alpha rule\n",
            ".roo/rules/beta.md": b"beta rule\n",
            ".roo/rules-architect/role-architect.md": b"architect role rule\n",
            ".roo/rules-reviewer/role-reviewer.md": b"reviewer role rule\n",
            ".roo/skills/code-review/SKILL.md": code_review,
            ".roo/skills/release-notes/SKILL.md": release_notes,
        },
        "ClaudeAgent": {
            ".claudeignore": ignore,
            ".mcp.json": docs_server + fetch_server + end_servers,
            ".claude/agents/01-architect.md": architect_md,
            ".claude/agents/02-reviewer.md": reviewer_md,
            ".claude/rules/alpha.md": b"alpha rule\n",
            ".claude/rules/beta.md": b"beta rule\n",
            ".claude/rules/role-architect.md": b"architect role rule\n",
            ".claude/rules/role-reviewer.md": b"reviewer role rule\n",
            ".claude/skills/code-review/SKILL.md": code_review,
            ".claude/skills/release-notes/SKILL.md": release_notes,
        },
        "Cline": {
            ".clineignore": ignore,
            ".cline/mcp_settings.json": zoo_servers.replace(b"alwaysAllow", b"autoApprove"),
            ".cline/skills/01-architect/SKILL.md": architect_md,
            ".cline/skills/02-reviewer/SKILL.md": reviewer_md,
            ".cline/rules/alpha.md": b"alpha rule\n",
            ".cline/rules/beta.md": b"beta rule\n",
            ".cline/rules/role-architect.md": b"architect role rule\n",
            ".cline/rules/role-reviewer.md": b"reviewer role rule\n",
            ".cline/skills/code-review/SKILL.md": code_review,
            ".cline/skills/release-notes/SKILL.md": release_notes,
        },
        "Codex": {
            ".codexignore": ignore,
            "AGENTS.md": agents,
            ".agents/skills/code-review/SKILL.md": code_review,
            ".agents/skills/release-notes/SKILL.md": release_notes,
            ".codex/config.toml": (
                b'[agents.architect]\ndescription = "Plans the architecture"\nprompt = """' + architect + b'"""\n\n'
                b'[agents.reviewer]\ndescription = "Reviews code"\nprompt = """' + reviewer + b'"""\n\n\n'
                b'[mcp_servers.docs]\ncommand = "npx"\nargs = ["-y", "@modelcontextprotocol/server-docs"]\n'
                b'enabled_tools = ["search", "fetch_page"]\nstartup_timeout_sec = 30\nenabled = true\n\n'
                b'[mcp_servers.docs.env]\nDOCS_API_KEY = "local-token"\n\n'
                b'[mcp_servers.fetch]\ncommand = "uvx"\nargs = ["mcp-server-fetch"]\n'
                b'enabled_tools = ["fetch"]\nstartup_timeout_sec = 60\nenabled = false\n\n'
                b'[mcp_servers.fetch.env]\nFETCH_TIMEOUT = "15"\n'
            ),
        },
        "OpenHands": {
            "AGENTS.md": agents,
            ".agents/skills/code-review/SKILL.md": code_review,
            ".agents/skills/release-notes/SKILL.md": release_notes,
            ".openhands/agents/architect.md": (
                b"---\nname: architect\ndescription: Plans the architecture\n" + tools + architect + b"\n"
            ),
            ".openhands/agents/reviewer.md": (
                b"---\nname: reviewer\ndescription: Reviews code\n" + tools + reviewer + b"\n"
            ),
            ".openhands/mcp.json": (
                docs_server + b',\n      "timeout": 30' + fetch_server + b',\n      "timeout": 60' + end_servers
            ),
            ".openhands/hooks.json": (
                b'{\n  "pre_tool_use": [\n    {\n      "matcher": "*",\n      "hooks": [\n        {\n'
                b'          "type": "command",\n          "command": "python3 -c \'import json,sys;'
                b'event=json.load(sys.stdin);data=event.get(\\"tool_input\\") or {};patterns=[\\".env\\", \\".venv\\"];'
                b'text=json.dumps(data);denied=[p for p in patterns if p in text];print(json.dumps({'
                b'\\"decision\\":\\"deny\\",\\"reason\\":\\"ignored path: \\"+\\",\\".join(denied)} if denied else {'
                b'\\"decision\\":\\"allow\\"}));\'"\n        }\n      ]\n    }\n  ]\n}\n'
            ),
        },
    }
    files = outputs[settings.builder]
    return files
