from platform_core.definitions.agents.eval_gate import EvalGate
from platform_core.evaluation import CaseOutcome, check_gate, summarize


def summary(score, f1):
    return {"metrics": {"score": score, "f1.pages": f1}}


def test_summary_means_and_usage():
    usage = dict(tokens_in=10, tokens_out=5, tool_calls=2, duration_ms=100)
    result = summarize(
        [
            CaseOutcome({"f1.pages": 1.0}, 1.0, True, True, usage),
            CaseOutcome({"f1.pages": 0.0}, 0.0, False, False, None),
        ]
    )
    assert result["metrics"] == {"f1.pages": 0.5, "score": 0.5}
    assert result["pass_rate"] == 0.5 and result["failures"] == 1 and result["tokens"] == 7.5


def test_minimums_and_baseline():
    gate = EvalGate(eval_set="golden", min={"f1.pages": 0.8})
    assert check_gate(gate, summary(0.9, 0.85), None).passed
    assert not check_gate(gate, summary(0.9, 0.7), None).passed
    worse = check_gate(gate, summary(0.9, 0.85), summary(0.9, 0.9))
    assert not worse.passed and worse.rows[0].baseline == 0.9
    gate.no_worse_than_published = False
    assert check_gate(gate, summary(0.9, 0.85), summary(0.9, 0.9)).passed


def test_score_is_the_default_metric():
    gate = EvalGate(eval_set="golden")
    assert check_gate(gate, summary(0.5, 0), None).passed
    assert not check_gate(gate, summary(0.5, 1), summary(0.6, 0)).passed
    assert not check_gate(EvalGate(eval_set="g", min={"f1.missing": 0}), summary(1, 1), None).passed
