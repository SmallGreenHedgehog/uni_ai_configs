from pathlib import Path

from pytest_bdd import scenarios

scenarios(
    Path(__file__).resolve().parent.parent
    / "features"
    / "cli"
    / "build"
    / "build_openhands_role_specific_rules.feature"
)
