class VMError(Exception):
    pass


_ARITY = {"PUSH": 1, "POP": 0, "DUP": 0, "SWAP": 0, "ADD": 0, "SUB": 0, "MUL": 0, "PRINT": 0,
          "JMP": 1, "JZ": 1, "CALL": 1, "RET": 0, "HALT": 0}


def run(program, max_steps=10_000):
    code, labels = [], {}
    for raw in program:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith(":") and len(line.split()) == 1:
            name = line[:-1]
            if name in labels:
                raise VMError(f"duplicate label {name}")
            labels[name] = len(code)
            continue
        op, *args = line.split()
        op = op.upper()
        if op not in _ARITY or len(args) != _ARITY[op]:
            raise VMError(f"bad instruction: {line}")
        if op == "PUSH":
            try:
                args = [int(args[0])]
            except ValueError:
                raise VMError(f"bad operand: {line}")
        code.append((op, args[0] if args else None))
    for op, arg in code:
        if op in ("JMP", "JZ", "CALL") and arg not in labels:
            raise VMError(f"unknown label {arg}")

    stack, calls, out, pc, steps = [], [], [], 0, 0

    def pop():
        if not stack:
            raise VMError("stack underflow")
        return stack.pop()

    while pc < len(code):
        steps += 1
        if steps > max_steps:
            raise VMError("step limit")
        op, arg = code[pc]
        pc += 1
        if op == "PUSH":
            stack.append(arg)
        elif op == "POP":
            pop()
        elif op == "DUP":
            v = pop()
            stack += [v, v]
        elif op == "SWAP":
            b, a = pop(), pop()
            stack += [b, a]
        elif op in ("ADD", "SUB", "MUL"):
            b, a = pop(), pop()
            stack.append(a + b if op == "ADD" else a - b if op == "SUB" else a * b)
        elif op == "PRINT":
            out.append(pop())
        elif op == "JMP":
            pc = labels[arg]
        elif op == "JZ":
            if pop() == 0:
                pc = labels[arg]
        elif op == "CALL":
            calls.append(pc)
            pc = labels[arg]
        elif op == "RET":
            if not calls:
                break
            pc = calls.pop()
        elif op == "HALT":
            break
    return out
