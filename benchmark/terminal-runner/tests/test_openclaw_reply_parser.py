"""Regression tests for OpenClaw JSON reply selection."""

import importlib.util
import sys
import types
from pathlib import Path
from unittest.mock import patch


def _load_agent():
    source = (
        Path(__file__).parents[1]
        / "external_agent"
        / "openclaw_external_agent.py"
    )
    modules = {}
    for name in (
        "harbor",
        "harbor.agents",
        "harbor.agents.base",
        "harbor.environments",
        "harbor.environments.base",
        "harbor.models",
        "harbor.models.agent",
        "harbor.models.agent.context",
    ):
        modules[name] = types.ModuleType(name)
    modules["harbor.agents.base"].BaseAgent = object
    modules["harbor.environments.base"].BaseEnvironment = object
    modules["harbor.models.agent.context"].AgentContext = object
    spec = importlib.util.spec_from_file_location(
        "terminal_runner_openclaw_reply_parser", source
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module.OpenClawExternalAgent


def test_json_array_is_not_descended_into_for_task_complete() -> None:
    agent = _load_agent()
    text = '[{"payloads":[{"text":"TASK_COMPLETE"}]}]'

    assert agent._try_parse_json(text) is None


def test_reply_after_json_array_is_selected() -> None:
    agent = _load_agent()
    text = (
        '[{"payloads":[{"text":"TASK_COMPLETE"}]}]\n'
        '{"payloads":[{"text":"real reply"}]}'
    )

    parsed = agent._try_parse_json(text)

    assert parsed == {"payloads": [{"text": "real reply"}]}


def test_bracketed_log_prefix_does_not_hide_object_reply() -> None:
    agent = _load_agent()
    text = '[INFO] OpenClaw response\n{"payloads":[{"text":"reply"}]}'

    parsed = agent._try_parse_json(text)

    assert parsed == {"payloads": [{"text": "reply"}]}
