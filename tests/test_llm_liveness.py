"""A real model can wait or act at moments the scripted agent never does."""

from pathlib import Path

import pytest

from crashproof import cli
from crashproof.agent.base import Action, Observation, Wait
from crashproof.agent.llm import CallBudget, Cassette
from crashproof.config import load_scenario_config
from crashproof.runtime.tools import ToolCall
from crashproof.sim.runner import run_seed
from crashproof.sim.scenario import Scenario

CONFIG = load_scenario_config()


class OneRefundThenWait:
    """Follows the normal steps, asks for the refund once, then only waits."""

    def __init__(self, scenario: Scenario) -> None:
        self._order = scenario.order
        self._steps = 0
        self._asked = False

    def next_action(self, obs: Observation) -> Action:
        order_id = self._order.order_id
        self._steps += 1
        if self._steps == 1:
            return ToolCall(tool="check_policy", args={"order_id": order_id})
        if self._steps == 2:
            return ToolCall(tool="create_return_label", args={"order_id": order_id})
        if obs.scan_received and not self._asked:
            self._asked = True
            args = {"order_id": order_id, "amount": self._order.paid_amount}
            return ToolCall(tool="issue_refund", args=args)
        return Wait()


def test_waiting_with_nothing_left_to_happen_never_leaves_a_case_open() -> None:
    stuck = [
        seed
        for seed in range(1, 201)
        if any(
            v.invariant == "I7"
            for v in run_seed(
                seed, "hardened", CONFIG, agent_factory=OneRefundThenWait
            ).violations
        )
    ]
    assert stuck == []


def test_record_skips_a_seed_whose_model_skips_a_step(tmp_path: Path) -> None:
    class RefundFirst:
        def generate(self, prompt: str) -> str:
            return (
                '{"action":"tool","tool":"issue_refund",'
                '"args":{"order_id":"ord-000001","amount":1}}'
            )

    outcome = cli.RecordOutcome()
    status = cli._record(2, CONFIG, tmp_path, RefundFirst(), CallBudget(), outcome)
    assert status == 1
    assert outcome.attempted == [1, 2]
    assert outcome.saved == []
    assert outcome.skipped == [(1, "illegal_step"), (2, "illegal_step")]
    assert list(tmp_path.iterdir()) == []


def test_record_refuses_cassettes_from_another_model(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    Cassette(1).save(tmp_path)
    before = sorted(p.name for p in tmp_path.iterdir())
    status = cli.main(
        [
            "record",
            "--seeds",
            "1",
            "--provider",
            "openai",
            "--base-url",
            "http://127.0.0.1:9/v1",
            "--model",
            "other-model",
            "--out-dir",
            str(tmp_path),
        ]
    )
    assert status == 2
    assert "another model" in capsys.readouterr().out
    assert sorted(p.name for p in tmp_path.iterdir()) == before
