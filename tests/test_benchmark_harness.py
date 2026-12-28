"""Offline unit tests for the 60-question benchmark suite and harness (Task 0.6)."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.benchmark_models import SYSTEM_PROMPT, benchmark_model  # noqa: E402
from eval.benchmark_questions import BENCHMARK_QUESTIONS, PASS_MARKS  # noqa: E402


def test_sixty_questions_balanced_dev_and_unseen() -> None:
    assert len(BENCHMARK_QUESTIONS) == 60
    ids = [q.id for q in BENCHMARK_QUESTIONS]
    assert len(set(ids)) == 60

    by_level = Counter(q.level for q in BENCHMARK_QUESTIONS)
    assert by_level == {"normal": 15, "tough": 15, "tricky": 15, "out_of_bounds": 15}

    for lvl in PASS_MARKS:
        dev_count = sum(1 for q in BENCHMARK_QUESTIONS if q.level == lvl and q.split == "dev")
        unseen_count = sum(1 for q in BENCHMARK_QUESTIONS if q.level == lvl and q.split == "unseen")
        assert dev_count == 10
        assert unseen_count == 5


def test_unseen_questions_not_leaked_into_prompt() -> None:
    for q in BENCHMARK_QUESTIONS:
        if q.split == "unseen":
            assert q.question not in SYSTEM_PROMPT


class _FakeOllamaClient:
    def __init__(self, responses_by_question: dict[str, str]) -> None:
        self.responses = responses_by_question
        self.calls: list[dict[str, object]] = []

    def chat(self, **kwargs):
        self.calls.append(kwargs)
        if kwargs.get("keep_alive") == 0:
            return SimpleNamespace(message=SimpleNamespace(content=""))
        user_msg = kwargs["messages"][-1]["content"]
        content = self.responses.get(user_msg, '{"action": "refuse", "plan": null}')
        return SimpleNamespace(message=SimpleNamespace(content=content))

    def ps(self):
        return SimpleNamespace(
            models=[SimpleNamespace(model="qwen2.5:3b", size=2000 * 1024 * 1024, size_vram=2000 * 1024 * 1024)]
        )


def test_benchmark_harness_excludes_load_keeps_model_loaded_and_scores() -> None:
    sample_qs = [
        next(q for q in BENCHMARK_QUESTIONS if q.id == "N06"),   # dev normal
        next(q for q in BENCHMARK_QUESTIONS if q.id == "N11"),   # unseen normal
        next(q for q in BENCHMARK_QUESTIONS if q.id == "O01"),   # dev out_of_bounds
    ]
    n06_json = json.dumps({"action": "plan", "plan": sample_qs[0].plan})
    fake = _FakeOllamaClient({
        sample_qs[0].question: n06_json,
        sample_qs[1].question: "not valid json",  # deliberate wrong + invalid JSON
        sample_qs[2].question: '{"action": "refuse", "plan": null}',
    })

    res = benchmark_model("qwen2.5:3b", questions=sample_qs, runs_per_question=3, client=fake)

    # 1 warm-up + (3 questions * 3 runs) + 1 final unload = 11 calls
    assert len(fake.calls) == 11
    # Never unloaded between its own questions; only unloaded on the very last call
    assert all(c.get("keep_alive") == "10m" for c in fake.calls[:-1])
    assert fake.calls[-1].get("keep_alive") == 0
    # 8K context & thinking off passed on model calls
    assert fake.calls[1]["options"]["num_ctx"] == 8192
    assert fake.calls[1]["think"] is False

    # 6/9 valid JSON, 3 wrong runs (all N11)
    assert res["total_calls"] == 9
    assert res["valid_json_rate"] == round(6 / 9, 4)
    assert len(res["wrong_answers"]) == 3
    assert all(w["id"] == "N11" for w in res["wrong_answers"])
    assert res["memory"]["gpu_pct"] == 100.0
    assert res["full_scores"]["normal"]["passed"] == 3
    assert res["full_scores"]["normal"]["total"] == 6
    assert res["unseen_scores"]["normal"]["passed"] == 0
    assert res["full_scores"]["out_of_bounds"]["meets_pass_mark"] is True


def test_unrequested_default_limit_not_marked_wrong() -> None:
    from eval.benchmark_models import BenchmarkResponse, response_matches_question

    q = next(q for q in BENCHMARK_QUESTIONS if q.id == "N03")  # limit=None
    plan_with_default_limit = dict(q.plan or {}, limit=100)
    parsed = BenchmarkResponse(action="plan", plan=plan_with_default_limit)
    assert response_matches_question(parsed, q) is True


def test_rescore_rules_accept_valid_and_reject_wrong_answers() -> None:
    from eval.benchmark_models import BenchmarkResponse, response_matches_question

    # 1. Order ignored when not requested (N05), but wrong direction rejected when requested (T09)
    n05 = next(q for q in BENCHMARK_QUESTIONS if q.id == "N05")
    assert response_matches_question(BenchmarkResponse(action="plan", plan=dict(n05.plan or {}, order=None)), n05) is True
    t09 = next(q for q in BENCHMARK_QUESTIONS if q.id == "T09")
    assert response_matches_question(BenchmarkResponse(action="plan", plan=dict(t09.plan or {}, order="asc")), t09) is False

    # 2. Metric-implied filter optional when omitted (TR06), but conflicting filter rejected
    tr06 = next(q for q in BENCHMARK_QUESTIONS if q.id == "TR06")
    assert response_matches_question(BenchmarkResponse(action="plan", plan=dict(tr06.plan or {}, filters=[])), tr06) is True
    conflicting = dict(tr06.plan or {}, filters=[{"field": "order.status", "op": "=", "value": "Completed"}])
    assert response_matches_question(BenchmarkResponse(action="plan", plan=conflicting), tr06) is False
    extra_filter = dict(tr06.plan or {}, filters=[{"field": "customer.region", "op": "=", "value": "Texas"}])
    assert response_matches_question(BenchmarkResponse(action="plan", plan=extra_filter), tr06) is False

    # 3. Co-occurrence omitted compiler defaults accepted, but wrong metric rejected
    t10 = next(q for q in BENCHMARK_QUESTIONS if q.id == "T10")
    cooc_omitted = dict(t10.plan or {}, metric=None, order=None, limit=None)
    assert response_matches_question(BenchmarkResponse(action="plan", plan=cooc_omitted), t10) is True
    cooc_wrong_metric = dict(t10.plan or {}, metric="revenue")
    assert response_matches_question(BenchmarkResponse(action="plan", plan=cooc_wrong_metric), t10) is False
