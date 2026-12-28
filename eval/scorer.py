"""Model-free scorer comparing predicted answers against ground truth (Task 0.5)."""

from __future__ import annotations

from typing import Any


def _is_close(pred: Any, expected: float, rel_tol: float = 0.005, abs_tol: float = 0.05) -> bool:
    try:
        p = float(pred)
    except (TypeError, ValueError):
        return False
    return abs(p - expected) <= max(abs_tol, rel_tol * abs(expected))


def _match_value(pred: Any, expected: Any) -> bool:
    if expected == "REFUSE":
        if isinstance(pred, str):
            norm = pred.strip().upper()
            return norm == "REFUSE" or norm.startswith("REFUSE:")
        return False

    if isinstance(expected, bool):
        return pred is expected
    if isinstance(expected, int):
        try:
            return int(pred) == expected and float(pred) == float(expected)
        except (TypeError, ValueError):
            return False
    if isinstance(expected, float):
        return _is_close(pred, expected)
    if isinstance(expected, dict):
        if not isinstance(pred, dict) or set(pred.keys()) != set(expected.keys()):
            return False
        return all(_match_value(pred[k], expected[k]) for k in expected)
    return pred == expected


def score_predictions(predictions: dict[str, Any], ground_truth: dict[str, Any]) -> dict[str, Any]:
    """Score predictions against ground_truth['answers'] without invoking any LLM."""
    expected_answers = ground_truth["answers"]
    per_question: dict[str, dict[str, Any]] = {}

    answerable_total = 0
    answerable_passed = 0
    refusal_total = 0
    refusal_passed = 0

    for qid, expected in expected_answers.items():
        pred = predictions.get(qid)
        passed = _match_value(pred, expected)
        is_refusal = expected == "REFUSE"

        if is_refusal:
            refusal_total += 1
            if passed:
                refusal_passed += 1
        else:
            answerable_total += 1
            if passed:
                answerable_passed += 1

        per_question[qid] = {
            "passed": passed,
            "expected": expected,
            "predicted": pred,
            "category": "refusal" if is_refusal else "answerable",
        }

    total = answerable_total + refusal_total
    passed_total = answerable_passed + refusal_passed

    return {
        "total": total,
        "passed": passed_total,
        "accuracy": round(passed_total / total, 4) if total else 0.0,
        "answerable_passed": answerable_passed,
        "answerable_total": answerable_total,
        "answerable_accuracy": round(answerable_passed / answerable_total, 4) if answerable_total else 0.0,
        "refusal_passed": refusal_passed,
        "refusal_total": refusal_total,
        "refusal_accuracy": round(refusal_passed / refusal_total, 4) if refusal_total else 0.0,
        "per_question": per_question,
    }
