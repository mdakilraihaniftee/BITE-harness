"""Sandboxed generated code and budgeted nested model requests for benchmark runs."""

from __future__ import annotations

import shutil
from types import SimpleNamespace

import numpy as np
import pytest

from openvlharness.agent.agent import MainAgent
from openvlharness.multi_agent.budget import AgentBudgetGuard, BudgetManager
from openvlharness.services.tools.python_executor_local import executor

BWRAP = shutil.which("bwrap") is not None


@pytest.mark.skipif(not BWRAP, reason="bubblewrap is not installed")
def test_sandboxed_code_cannot_read_labels_repository_or_network(tmp_path, monkeypatch):
    secret = tmp_path / "labels.tsv"
    secret.write_text("index\tanswer\n0\tC\n")
    monkeypatch.setenv(executor.SANDBOX_ENV, "required")
    code = (
        "import os, socket\n"
        f"try:\n    open({str(secret)!r}).read(); leak = 'READ'\nexcept Exception as e:\n    leak = type(e).__name__\n"
        f"try:\n    os.listdir({str(executor.__file__.rsplit('/openvlharness', 1)[0])!r} + '/data'); repo = 'LISTED'\n"
        "except Exception as e:\n    repo = type(e).__name__\n"
        "try:\n    socket.create_connection(('1.1.1.1', 80), timeout=2); net = 'OPEN'\nexcept Exception as e:\n    net = 'BLOCKED'\n"
        "total = float(values.sum())\nprint(leak, repo, net, total)\n"
    )
    context = executor.prepare_execution_context({"values": np.array([1.0, 2.0, 3.5])})
    output = executor.execute_python_code(code, context, timeout_seconds=30)["printed_output"]
    leak, repo, net, total = output.split()
    assert leak == "FileNotFoundError" and repo == "FileNotFoundError" and net == "BLOCKED"
    assert float(total) == 6.5


def test_sandbox_refuses_to_fall_back_without_bubblewrap(monkeypatch):
    monkeypatch.setenv(executor.SANDBOX_ENV, "required")
    monkeypatch.setattr(executor, "_bwrap", lambda: None)
    with pytest.raises(RuntimeError, match="bubblewrap is unavailable"):
        executor.execute_python_code("x = 1", executor.prepare_execution_context({}), timeout_seconds=5)


def test_unknown_sandbox_mode_is_an_error(monkeypatch):
    monkeypatch.setenv(executor.SANDBOX_ENV, "maybe")
    with pytest.raises(RuntimeError):
        executor.sandbox_mode()


def _agent(model_requests: int):
    manager = BudgetManager({"tool_calls": 5, "model_requests": model_requests}, {"worker": {"tool_calls": 5, "model_requests": model_requests}})
    agent = MainAgent.__new__(MainAgent)
    agent.budget_guard = AgentBudgetGuard(manager, "worker")
    agent.capabilities = {"Python_Coding_Agent_Tool": SimpleNamespace(nested_model_requests=1),
                          "Zoom_In_Tool": SimpleNamespace()}
    return agent, manager


def test_nested_code_generation_request_is_charged_to_the_model_budget():
    agent, manager = _agent(model_requests=3)
    assert agent.budget_guard.reserve("tool_calls")
    assert agent._reserve_nested_model_requests("Python_Coding_Agent_Tool")
    assert manager.used("worker", "model_requests") == 1
    assert agent._reserve_nested_model_requests("Zoom_In_Tool")
    assert manager.used("worker", "model_requests") == 1


def test_nested_request_denial_refunds_the_tool_call():
    agent, manager = _agent(model_requests=1)
    assert agent.budget_guard.reserve("model_requests")
    assert agent.budget_guard.reserve("tool_calls")
    assert manager.used("worker", "tool_calls") == 1
    assert not agent._reserve_nested_model_requests("Python_Coding_Agent_Tool")
    assert manager.used("worker", "tool_calls") == 0
    assert manager.used("worker", "model_requests") == 1


def test_coding_capability_declares_its_nested_request():
    from openvlharness.capabilities.coding import Capability

    assert Capability.nested_model_requests == 1
