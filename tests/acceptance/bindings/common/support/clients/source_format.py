from pathlib import Path

from entities import Rule
from infrastructure.repositories import MarkdownRulesRepository
from tests.acceptance.bindings.common.support.clients.file import YamlFileClient


class ControlRulesRepository(MarkdownRulesRepository):
    replacement = "alternative control rule\n"

    def get_rules(self) -> list[Rule]:
        rules = super().get_rules()
        rules[0] = rules[0].model_copy(update={"content": self.replacement})
        return rules


def register_control_format(root: Path, name: str, yaml_file_client: YamlFileClient) -> None:
    path = root / "source_formats.yaml"
    registry = yaml_file_client.read(path)
    assert name not in registry
    registry[name] = {
        **registry["uni-zoo-role-dirs"],
        "rules_repository": f"{ControlRulesRepository.__module__}.{ControlRulesRepository.__name__}",
    }
    yaml_file_client.write(path, registry)
