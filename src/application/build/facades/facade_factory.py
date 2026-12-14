from pathlib import Path

from application.build.facades.base_config_builder_facade import BaseConfigBuilderFacade
from application.repository_set import RepositorySet
from utils.reflection.subclass_resolution import get_subclass_by_name


def create_builder_facade(
    name: str,
    root_dir: Path,
    repository_set: RepositorySet,
    role_specific_rules_merge_mode: str,
) -> BaseConfigBuilderFacade:
    facade_class = get_subclass_by_name(BaseConfigBuilderFacade, f"{name}BuilderFacade")
    facade = facade_class(
        root_dir=root_dir,
        repository_set=repository_set,
        role_specific_rules_merge_mode=role_specific_rules_merge_mode,
    )
    return facade
