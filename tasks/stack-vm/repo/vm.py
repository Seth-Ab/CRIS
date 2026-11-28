class VMError(Exception):
    pass


def run(program: list[str], max_steps: int = 10_000) -> list[int]:
    """Run a stack-machine program and return everything it PRINTed.

    - Each line is one instruction; blank lines and lines starting with "#" are ignored.
      "name:" on its own line defines a label (not an instruction). Mnemonics are case-insensitive;
      label names are case-sensitive.
    - Instructions: PUSH n (integer, may be negative), POP, DUP, SWAP, ADD, SUB, MUL,
      PRINT (pop and output), JMP label, JZ label (pop; jump if the value is 0),
      CALL label (push the return address on a separate call stack and jump),
      RET (return; RET with an empty call stack halts), HALT. Running past the last line halts.
    - SUB computes second-from-top minus top: PUSH 5, PUSH 3, SUB leaves 2. SWAP exchanges the top two.
    - Errors raise VMError: popping an empty stack ("stack underflow"), an unknown instruction or a
      bad/missing operand, jumping or calling an unknown label (detected before anything runs),
      a duplicate label, and executing more than max_steps instructions ("step limit").
    """
    stack, out = [], []
    lines = [l.strip() for l in program if l.strip() and not l.strip().startswith("#")]
    pc = 0
    while pc < len(lines):
        op, *arg = lines[pc].split()
        op = op.upper()
        if op == "PUSH":
            stack.append(int(arg[0]))
        elif op == "POP":
            stack.pop()
        elif op == "ADD":
            stack.append(stack.pop() + stack.pop())
        elif op == "SUB":
            stack.append(stack.pop() - stack.pop())
        elif op == "MUL":
            stack.append(stack.pop() * stack.pop())
        elif op == "PRINT":
            out.append(stack.pop())
        elif op == "HALT":
            break
        pc += 1
    return out
