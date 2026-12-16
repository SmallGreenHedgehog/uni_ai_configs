import pytest

from tests.acceptance.bindings.common.support.context import ScenarioState


@pytest.fixture
def scenario_state() -> ScenarioState:
    state = ScenarioState()
    return state
