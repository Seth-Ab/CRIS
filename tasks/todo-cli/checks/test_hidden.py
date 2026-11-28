import io
import json

from todo import main


def run(tmp, *args):
    o, e = io.StringIO(), io.StringIO()
    code = main(["--file", str(tmp / "t.json"), *args], out=o, err=e)
    return code, o.getvalue(), e.getvalue()


def test_add_list(tmp_path):
    assert run(tmp_path, "add", "a") == (0, "added 1\n", "")
    run(tmp_path, "add", "b")
    assert run(tmp_path, "list") == (0, "1. [ ] a\n2. [ ] b\n", "")


def test_done_and_filter(tmp_path):
    run(tmp_path, "add", "a")
    run(tmp_path, "add", "b")
    assert run(tmp_path, "done", "1") == (0, "done 1\n", "")
    assert run(tmp_path, "list")[1] == "1. [x] a\n2. [ ] b\n"
    assert run(tmp_path, "list", "--status", "open")[1] == "2. [ ] b\n"
    assert run(tmp_path, "list", "--status", "done")[1] == "1. [x] a\n"
    assert run(tmp_path, "list", "--status", "all")[1] == "1. [x] a\n2. [ ] b\n"


def test_remove_never_reuses_ids(tmp_path):
    run(tmp_path, "add", "a")
    run(tmp_path, "add", "b")
    assert run(tmp_path, "remove", "2") == (0, "removed 2\n", "")
    assert run(tmp_path, "add", "c")[1] == "added 3\n"
    run(tmp_path, "remove", "3")
    assert run(tmp_path, "add", "d")[1] == "added 4\n"
    assert run(tmp_path, "list")[1] == "1. [ ] a\n4. [ ] d\n"


def test_unknown_ids(tmp_path):
    run(tmp_path, "add", "a")
    assert run(tmp_path, "done", "9") == (1, "", "error: no item 9\n")
    assert run(tmp_path, "remove", "9") == (1, "", "error: no item 9\n")
    assert run(tmp_path, "list")[1] == "1. [ ] a\n"


def test_legacy_file(tmp_path):
    (tmp_path / "t.json").write_text(json.dumps(
        [{"id": 1, "text": "old", "done": True}, {"id": 4, "text": "x", "done": False}]))
    assert run(tmp_path, "list")[1] == "1. [x] old\n4. [ ] x\n"
    assert run(tmp_path, "add", "new")[1] == "added 5\n"
    assert run(tmp_path, "list", "--status", "open")[1] == "4. [ ] x\n5. [ ] new\n"
