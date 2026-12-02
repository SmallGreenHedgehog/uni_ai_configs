FIXTURES = [
    "tests.acceptance.fixtures.clients",
    "tests.acceptance.fixtures.context",
    "tests.acceptance.fixtures.datasets",
    "tests.acceptance.fixtures.workspace",
]

STEP_DEFINITIONS = [
    "tests.acceptance.step_definitions.build_steps.common",
    "tests.acceptance.step_definitions.build_steps.codex",
    "tests.acceptance.step_definitions.build_steps.zoocode",
    "tests.acceptance.step_definitions.build_steps.claude_agent",
    "tests.acceptance.step_definitions.build_steps.openhands",
    "tests.acceptance.step_definitions.build_steps.cline",
    "tests.acceptance.step_definitions.build_steps.role_specific_rules",
    "tests.acceptance.step_definitions.init_steps",
]

pytest_plugins = FIXTURES + STEP_DEFINITIONS
