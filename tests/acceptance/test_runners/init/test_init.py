from pathlib import Path

from pytest_bdd import scenarios

scenarios(Path(__file__).resolve().parents[2] / "features" / "cli" / "init" / "init_agent_config.feature")
