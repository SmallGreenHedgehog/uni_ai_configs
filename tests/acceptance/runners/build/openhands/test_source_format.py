from pathlib import Path

from pytest_bdd import scenarios

scenarios(Path(__file__).resolve().parents[3] / "features" / "cli" / "build" / "openhands" / "source_format.feature")
