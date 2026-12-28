FIXTURES = [
    "tests.acceptance.bindings.common.fixtures.clients",
    "tests.acceptance.bindings.common.fixtures.context",
    "tests.acceptance.bindings.common.fixtures.datasets",
    "tests.acceptance.bindings.common.fixtures.source_format",
    "tests.acceptance.bindings.common.fixtures.workspace",
]

STEP_DEFINITIONS = [
    "tests.acceptance.bindings.build.step_definitions.common",
    "tests.acceptance.bindings.build.step_definitions.source_format",
    "tests.acceptance.bindings.init.step_definitions.init_creation",
    "tests.acceptance.bindings.init.step_definitions.init_idempotency",
    "tests.acceptance.bindings.build.facades.base.step_definitions.common",
    "tests.acceptance.bindings.build.builders.base.step_definitions.roles",
    "tests.acceptance.bindings.build.builders.base.step_definitions.rules",
    "tests.acceptance.bindings.build.builders.base.step_definitions.ignore",
    "tests.acceptance.bindings.build.builders.base.step_definitions.skills",
    "tests.acceptance.bindings.build.builders.base.step_definitions.mcp",
    "tests.acceptance.bindings.build.builders.codex.step_definitions.mcp",
    "tests.acceptance.bindings.build.builders.zoocode.step_definitions.roles",
    "tests.acceptance.bindings.build.builders.zoocode.step_definitions.rules",
    "tests.acceptance.bindings.build.builders.claude_agent.step_definitions.roles",
    "tests.acceptance.bindings.build.builders.claude_agent.step_definitions.rules",
    "tests.acceptance.bindings.build.builders.cline.step_definitions.roles",
    "tests.acceptance.bindings.build.builders.cline.step_definitions.rules",
    "tests.acceptance.bindings.build.builders.cline.step_definitions.skills",
    "tests.acceptance.bindings.build.builders.codex.step_definitions.roles",
    "tests.acceptance.bindings.build.builders.openhands.step_definitions.roles",
    "tests.acceptance.bindings.build.builders.openhands.step_definitions.ignore",
]

pytest_plugins = FIXTURES + STEP_DEFINITIONS
