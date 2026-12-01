from pathlib import Path

from cris.harness import HARNESS_DIR, harness_hash, render, system_prompt
from cris.optimize import _allowed, extract_json
from cris.stats import paired_bootstrap
from cris.tasks import load_tasks


def test_render(tmp_path: Path):
    aid = render(HARNESS_DIR, "glm", tmp_path)
    text = (tmp_path / ".opencode/agents" / f"{aid}.md").read_text()
    assert text.startswith("---\n") and "\nmodel: " in text
    assert "<!--" not in system_prompt(HARNESS_DIR, "glm")
    assert (tmp_path / ".opencode/plugins/cris-params/index.ts").exists()
    assert harness_hash(HARNESS_DIR, "glm") != harness_hash(HARNESS_DIR, "kimi")


def test_tasks_have_checks():
    tasks = load_tasks("all")
    assert {t.split for t in tasks} == {"evolve", "heldout", "smoke"}
    for t in tasks:
        assert t.repo.is_dir() and any(t.checks.glob("test_*.py")), t.id


def test_bootstrap():
    base = {f"t{i}": 0.0 for i in range(10)}
    better = {f"t{i}": 1.0 if i < 7 else 0.0 for i in range(10)}
    assert paired_bootstrap(base, better)["lo"] > 0
    assert paired_bootstrap(base, base)["lo"] == 0


def test_extract_json_and_allowed():
    assert extract_json('blah\n```json\n{"keep": [1]}\n```') == {"keep": [1]}
    assert extract_json('x {"a": 1} y') == {"a": 1}
    assert _allowed("overlays/glm.md", "glm") and not _allowed("overlays/kimi.md", "glm")
    assert _allowed("base.md", "glm") and not _allowed("../config.yaml", "glm")
    # shared files frozen: own overlay/params still allowed, base.md and plugins not
    assert _allowed("overlays/glm.md", "glm", False) and _allowed("models/glm.yaml", "glm", False)
    assert not _allowed("base.md", "glm", False) and not _allowed("plugins/x/index.ts", "glm", False)


def test_shared_edit_models():
    from cris.optimize import shared_edits_ok
    assert shared_edits_ok({"optimize": {}}, "bonsai")
    assert not shared_edits_ok({"optimize": {"shared_edit_models": []}}, "glm")
    cfg = {"optimize": {"shared_edit_models": ["glm"]}}
    assert shared_edits_ok(cfg, "glm") and not shared_edits_ok(cfg, "bonsai")


def test_eval_settings_per_model():
    import pytest
    from cris.evaluate import eval_settings
    cfg = {"eval": {"rollouts": 2, "concurrency": 3, "timeout_s": 600,
                    "per_model": {"slow": {"concurrency": 1, "timeout_s": 2400}}}}
    assert eval_settings(cfg, "slow") == {"rollouts": 2, "concurrency": 1, "timeout_s": 2400}
    assert eval_settings(cfg, "glm") == {"rollouts": 2, "concurrency": 3, "timeout_s": 600}
    assert eval_settings({"eval": {"concurrency": 3}}, "glm") == {"concurrency": 3}
    cfg["eval"]["per_model"]["slow"]["rollouts"] = 1
    with pytest.raises(ValueError):
        eval_settings(cfg, "slow")
