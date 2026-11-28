from importlib.resources import files

from infrastructure.repositories import PackagePipelinesTemplateRepository


def test_returns_all_pipeline_templates() -> None:
    templates = PackagePipelinesTemplateRepository().get_pipeline_templates()

    relative_paths = [str(template.relative_path) for template in templates]
    assert relative_paths == ["pipelines/bugfix.yaml", "pipelines/feature.yaml", "pipelines/refactoring.yaml"]


def test_template_content_matches_package_file() -> None:
    templates = PackagePipelinesTemplateRepository().get_pipeline_templates()

    for template in templates:
        source = files("templates") / str(template.relative_path)
        assert template.content == source.read_text(encoding="utf-8")
