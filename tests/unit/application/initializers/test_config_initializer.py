from pathlib import Path

from application.config_repositories import TemplateRepositories
from application.initializers import ConfigInitializer
from infrastructure.repositories import (
    PackageIgnoreTemplateRepository,
    PackagePipelinesTemplateRepository,
    PackageRolesTemplateRepository,
    PackageRulesTemplateRepository,
)

EXPECTED_RELATIVE_PATHS = [
    "roles.yaml",
    "ignore",
    "rules/architecture.md",
    "rules/branches.md",
    "rules/code-style.md",
    "rules/commits.md",
    "pipelines/feature.yaml",
    "pipelines/bugfix.yaml",
    "pipelines/refactoring.yaml",
]


def create_repositories() -> TemplateRepositories:
    repositories = TemplateRepositories(
        roles=PackageRolesTemplateRepository(),
        rules=PackageRulesTemplateRepository(),
        ignore=PackageIgnoreTemplateRepository(),
        pipelines=PackagePipelinesTemplateRepository(),
    )
    return repositories


def test_creates_all_template_files(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    initializer = ConfigInitializer(agents_dir=agents_dir, repositories=create_repositories())

    created_files, skipped_files = initializer.initialize()

    assert skipped_files == []
    relative_paths = sorted(str(path.relative_to(agents_dir)) for path in created_files)
    assert relative_paths == sorted(EXPECTED_RELATIVE_PATHS)


def test_skips_existing_files(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    agents_dir.mkdir(parents=True)
    existing = agents_dir / "roles.yaml"
    existing.write_text("roles: []\n", encoding="utf-8")
    initializer = ConfigInitializer(agents_dir=agents_dir, repositories=create_repositories())

    created_files, skipped_files = initializer.initialize()

    assert skipped_files == [existing]
    assert existing.read_text(encoding="utf-8") == "roles: []\n"
    assert existing not in created_files


def test_second_run_creates_nothing(tmp_path: Path) -> None:
    agents_dir = tmp_path / "config" / "agents"
    initializer = ConfigInitializer(agents_dir=agents_dir, repositories=create_repositories())
    initializer.initialize()

    created_files, skipped_files = initializer.initialize()

    assert created_files == []
    assert len(skipped_files) == len(EXPECTED_RELATIVE_PATHS)
