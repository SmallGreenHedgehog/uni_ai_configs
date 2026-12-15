from pathlib import Path

from pytest_bdd import then

from infrastructure.repositories import MarkdownRulesRepository
from infrastructure.settings import settings


@then("каталог .claude/rules содержит только файлы правил из каталога конфигурации агентов")
def claude_rules_dir_matches(workspace: Path) -> None:
    rules = MarkdownRulesRepository(settings.agents_dir).get_rules()
    generated_names = {path.name for path in (workspace / ".claude" / "rules").glob("*")}
    expected_names = {rule.filename for rule in rules}
    assert generated_names == expected_names
