import shutil
from pathlib import Path

from entities import Rule


def read_general_rules(agents_dir: Path) -> list[Rule]:
    rules_dir = agents_dir / "rules"
    rules = [
        Rule(filename=path.name, content=path.read_text(encoding="utf-8"))
        for path in sorted(rules_dir.glob("*.md"))
    ]
    return rules


def read_role_specific_rules(agents_dir: Path) -> dict[str, list[Rule]]:
    role_specific_dir = agents_dir / "rules" / "role-specific"
    rules_by_slug: dict[str, list[Rule]] = {}
    if role_specific_dir.is_dir():
        for role_dir in sorted(role_specific_dir.iterdir()):
            if role_dir.is_dir():
                rules_by_slug[role_dir.name] = [
                    Rule(filename=path.name, content=path.read_text(encoding="utf-8"))
                    for path in sorted(role_dir.glob("*.md"))
                ]
    return rules_by_slug


def read_directory_files(directory: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    if directory.is_dir():
        files = {
            path.name: path.read_text(encoding="utf-8")
            for path in sorted(directory.iterdir())
            if path.is_file()
        }
    return files


def write_role_specific_rules(agents_dir: Path, role_specific_rules: dict[str, list[Rule]]) -> None:
    for slug, rules in role_specific_rules.items():
        for rule in rules:
            write_role_specific_rule(agents_dir, slug, rule)


def write_role_specific_rule(agents_dir: Path, slug: str, rule: Rule) -> None:
    role_dir = agents_dir / "rules" / "role-specific" / slug
    role_dir.mkdir(parents=True, exist_ok=True)
    path = role_dir / rule.filename
    path.write_text(rule.content, encoding="utf-8")


def remove_role_specific_rules(agents_dir: Path, slug: str) -> None:
    role_dir = agents_dir / "rules" / "role-specific" / slug
    shutil.rmtree(role_dir, ignore_errors=True)
