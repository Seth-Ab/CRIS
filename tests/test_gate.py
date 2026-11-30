from cris.gate import decide, disagreements

OPT = {"bootstrap_samples": 2000, "ci_level": 0.95, "cost_metric": "tokens", "min_cost_reduction": 0.05,
       "min_fix_rollouts": 3, "flaky_tasks": ["flaky"]}


def recs(scores: dict[str, list[float]], tokens: float) -> list[dict]:
    return [{"task": t, "rollout": i, "score": s, "tokens_out": tokens, "tokens_reasoning": 0, "steps": 10,
             "duration_s": 100.0} for t, ss in scores.items() for i, s in enumerate(ss)]


def test_round1_shape_is_accepted_by_cost_tiebreak():
    base = {f"t{i}": [1, 1] for i in range(13)} | {"a": [0, 0, 0, 0], "b": [1, 0, 0, 1]}
    cand = {t: [1] * len(v) for t, v in base.items()}
    d = decide(recs(base, 23000), recs(cand, 18500), OPT)
    assert d["ci"]["lo"] == 0
    assert d["verdict"] == "accepted" and "cheaper" in d["reason"]
    assert d["fixed"] == ["a", "b"] and d["regressions"] == []


def test_solid_fix_without_cost_gain_is_promising_not_rejected():
    base = {f"t{i}": [1, 1] for i in range(13)} | {"a": [0, 0, 0, 0], "b": [1, 0, 0, 0]}
    cand = {t: [1] * len(v) for t, v in base.items()}
    d = decide(recs(base, 20000), recs(cand, 20000), OPT)
    assert d["verdict"] == "promising" and d["fixed"] == ["a", "b"]


def test_noise_floor_shape_is_rejected():
    # The real noise floor: unchanged harness, two flips on 2 runs each, tokens up.
    base = {f"t{i}": [1, 1] for i in range(13)} | {"a": [0, 0], "b": [1, 0]}
    cand = {t: [1, 1] for t in base}
    d = decide(recs(base, 23800), recs(cand, 27300), OPT)
    assert d["fixed"] == [] and d["verdict"] == "rejected"


def test_flaky_task_never_counts_as_fixed_or_regressed():
    base = {f"t{i}": [1, 1, 1] for i in range(10)} | {"flaky": [0, 0, 0, 0]}
    cand = {f"t{i}": [1, 1, 1] for i in range(10)} | {"flaky": [1, 1, 1, 1]}
    d = decide(recs(base, 100), recs(cand, 100), OPT)
    assert d["fixed"] == [] and d["flaky_flips"] == ["flaky"] and d["verdict"] == "rejected"
    d = decide(recs(cand, 100), recs(base, 100), OPT)
    assert d["regressions"] == []


def test_big_pass_gain_is_accepted():
    base = {f"t{i}": [0, 0] for i in range(12)}
    cand = {f"t{i}": [1, 1] for i in range(12)}
    assert decide(recs(base, 1), recs(cand, 1), OPT)["verdict"] == "accepted"


def test_cheaper_but_regressing_is_not_accepted():
    base = {f"t{i}": [1, 1] for i in range(10)}
    cand = {f"t{i}": [1, 1] for i in range(9)} | {"t9": [0, 0]}
    d = decide(recs(base, 20000), recs(cand, 10000), OPT)
    assert d["verdict"] == "rejected" and d["regressions"] == ["t9"]


def test_no_change_is_rejected():
    base = {f"t{i}": [1, 0] for i in range(10)}
    assert decide(recs(base, 100), recs(base, 100), OPT)["verdict"] == "rejected"


def test_disagreements():
    assert disagreements(recs({"a": [1], "b": [0]}, 1), recs({"a": [1], "b": [1]}, 1)) == ["b"]
