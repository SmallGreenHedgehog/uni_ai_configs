FIXTURES = [
    "tests.acceptance.bindings.common.fixtures.clients",
    "tests.acceptance.bindings.common.fixtures.context",
    "tests.acceptance.bindings.common.fixtures.datasets",
    "tests.acceptance.bindings.common.fixtures.workspace",
]

STEP_DEFINITIONS = [
    "tests.acceptance.bindings.common.step_definitions.build.common",
    "tests.acceptance.bindings.common.step_definitions.init.init_creation",
    "tests.acceptance.bindings.common.step_definitions.init.init_idempotency",
    "tests.acceptance.bindings.facades.base.step_definitions.common",
    "tests.acceptance.bindings.builders.base.step_definitions.roles",
    "tests.acceptance.bindings.builders.base.step_definitions.rules",
    "tests.acceptance.bindings.builders.base.step_definitions.ignore",
    "tests.acceptance.bindings.builders.zoocode.step_definitions.roles",
    "tests.acceptance.bindings.builders.zoocode.step_definitions.rules",
    "tests.acceptance.bindings.builders.claude_agent.step_definitions.roles",
    "tests.acceptance.bindings.builders.claude_agent.step_definitions.rules",
    "tests.acceptance.bindings.builders.cline.step_definitions.roles",
    "tests.acceptance.bindings.builders.cline.step_definitions.rules",
    "tests.acceptance.bindings.builders.codex.step_definitions.roles",
    "tests.acceptance.bindings.builders.openhands.step_definitions.roles",
    "tests.acceptance.bindings.builders.openhands.step_definitions.ignore",
]

pytest_plugins = FIXTURES + STEP_DEFINITIONS
