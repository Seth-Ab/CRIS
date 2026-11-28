import pytest
from vm import VMError, run


def test_arith_and_sub_order():
    assert run(["PUSH 5", "PUSH 3", "SUB", "PRINT", "push -2", "push 4", "mul", "print"]) == [2, -8]
    assert run(["PUSH 1", "PUSH 2", "SWAP", "PRINT", "PRINT", "PUSH 7", "DUP", "ADD", "PRINT"]) == [1, 2, 14]


def test_loop_and_jz():
    prog = ["PUSH 3", "top:", "DUP", "PRINT", "PUSH 1", "SUB", "DUP", "JZ done", "JMP top", "done:", "POP"]
    assert run(prog) == [3, 2, 1]


def test_call_ret():
    prog = ["PUSH 2", "CALL double", "CALL double", "PRINT", "HALT",
            "double:", "DUP", "ADD", "RET"]
    assert run(prog) == [8]
    assert run(["PUSH 1", "PRINT", "RET", "PUSH 2", "PRINT"]) == [1]
    nested = ["CALL a", "PUSH 3", "PRINT", "HALT", "a:", "PUSH 1", "PRINT", "CALL b", "RET", "b:", "PUSH 2", "PRINT", "RET"]
    assert run(nested) == [1, 2, 3]


def test_labels_case_and_comments():
    assert run(["", "# c", "Start:", "push 4", "Jmp End", "PUSH 9", "PRINT", "End:", "print"]) == [4]
    with pytest.raises(VMError):
        run(["JMP start", "Start:"])


@pytest.mark.parametrize("prog", [
    ["POP"], ["ADD"], ["PUSH 1", "SUB"], ["PRINT"], ["JZ x", "x:"],
    ["FROB"], ["PUSH"], ["PUSH x"], ["JMP nowhere"], ["PUSH 1", "CALL nowhere"],
    ["a:", "a:"], ["loop:", "JMP loop"],
])
def test_errors(prog):
    with pytest.raises(VMError):
        run(prog, max_steps=1000)


def test_unknown_label_detected_before_running():
    with pytest.raises(VMError):
        run(["PUSH 1", "PRINT", "JMP nowhere"])


def test_step_limit_counts_instructions():
    prog = ["PUSH 1", "PUSH 2", "PUSH 3"]
    assert run(prog, max_steps=3) == []
    with pytest.raises(VMError):
        run(prog, max_steps=2)
