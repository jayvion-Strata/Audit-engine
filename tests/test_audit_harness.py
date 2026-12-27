import json
import random
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.calculator import ProrationCalculator  # noqa: E402

CASES = json.loads((ROOT / "fixtures" / "golden_cases.json").read_text(encoding="utf-8"))


def make(inputs):
    return ProrationCalculator(acv=inputs["acv"], days_elapsed=inputs["days_elapsed"], discount=inputs["discount"])


@pytest.mark.parametrize("case", CASES, ids=[c["case_id"] for c in CASES])
def test_known_answers(case):
    result = make(case["inputs"]).audit(case["candidate_submission"])
    assert result["verdict"] == case["expected_verdict"]
    assert result["error_code"] == case["expected_error"]


def test_worked_example_in_readme():
    truth = make({"acv": 36500, "days_elapsed": 73, "discount": 2500}).get_ground_truth()
    assert truth["unearned_gross"] == Decimal("29200.00")
    assert truth["etf_penalty"] == Decimal("5840.00")
    assert truth["tax_adjustment"] == Decimal("3129.00")
    assert truth["final_payout"] == Decimal("23989.00")


def test_signing_credit_is_kept_from_day_180():
    assert make({"acv": 36500, "days_elapsed": 179, "discount": 2500}).get_ground_truth()["clawback"] == 2500
    assert make({"acv": 36500, "days_elapsed": 180, "discount": 2500}).get_ground_truth()["clawback"] == 0


def test_correct_answer_always_passes_and_mistakes_never_do():
    rng = random.Random(1)
    for _ in range(2000):
        calc = ProrationCalculator(rng.randint(25, 85) * 1000, rng.randint(45, 110), rng.randint(2, 6) * 1000)
        assert calc.audit(float(calc.get_ground_truth()["final_payout"]))["verdict"] == "PASS"
        for code, value in calc.get_diagnostic_traps().items():
            result = calc.audit(float(value))
            assert (result["verdict"], result["error_code"]) == ("FAIL", code)
