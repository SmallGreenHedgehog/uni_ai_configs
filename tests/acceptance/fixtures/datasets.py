import pytest

from entities import IgnoreEntry, Role, Rule
from tests.acceptance.support.factories import IgnoreFactory, RoleFactory, RuleFactory


@pytest.fixture
def default_roles() -> list[Role]:
    roles = RoleFactory.create_defaults()
    return roles


@pytest.fixture
def default_rules() -> list[Rule]:
    rules = RuleFactory.create_defaults()
    return rules


@pytest.fixture
def default_ignore_entries() -> list[IgnoreEntry]:
    entries = IgnoreFactory.create_defaults()
    return entries


@pytest.fixture
def default_pipeline_documents() -> list[dict]:
    documents = [
        {
            "document": {
                "dsl": "1.0.0",
                "namespace": "uni-ai",
                "name": "feature",
                "version": "0.1.0",
                "summary": "Feature delivery pipeline",
            },
            "do": [
                {
                    "analyze": {
                        "call": "agent",
                        "with": {"agent": "architect", "prompt": "Analyze the request"},
                        "then": "ask_user",
                    }
                },
                {
                    "ask_user": {
                        "listen": {"to": {"one": {"with": {"type": "human.reply"}}}},
                        "then": "verify",
                    }
                },
                {
                    "verify": {
                        "fork": {
                            "compete": False,
                            "branches": [
                                {
                                    "tests": {
                                        "do": [
                                            {
                                                "run_tests": {
                                                    "call": "agent",
                                                    "with": {"agent": "reviewer", "prompt": "Run the tests"},
                                                    "then": "exit",
                                                }
                                            }
                                        ]
                                    }
                                }
                            ],
                        },
                        "then": "exit",
                    }
                },
            ],
        }
    ]
    return documents
