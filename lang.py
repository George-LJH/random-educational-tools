from typing import Any
from collections import deque
import shlex
from pathlib import Path
import sys
import random

variables: dict[Any, Any] = {}
def evaluate(tokens, variables):
    token = tokens.popleft()
    if token == "let":
        name = tokens.popleft()
        value = evaluate(tokens, variables)
        variables[name] = value
        return value
    elif token == "show":
        val = evaluate(tokens, variables)
        print(val)
        return val
    elif token == "add":
        return evaluate(tokens, variables) + evaluate(tokens, variables)
    elif token == "divide":
        return evaluate(tokens, variables) / evaluate(tokens, variables)
    elif token == "subtract":
        return evaluate(tokens, variables) - evaluate(tokens, variables)
    elif token == "multiply":
        return evaluate(tokens, variables) * evaluate(tokens, variables)
    elif token == "input":
        return input()
    elif token == "gt":
        return evaluate(tokens, variables) > evaluate(tokens, variables)
    elif token == "lt":
        return evaluate(tokens, variables) < evaluate(tokens, variables)
    elif token == "eq":
        return evaluate(tokens, variables) == evaluate(tokens, variables)
    elif token == "gte":
        return evaluate(tokens, variables) >= evaluate(tokens, variables)
    elif token == "lte":
        return evaluate(tokens, variables) <= evaluate(tokens, variables)
    elif token == "and":
        return evaluate(tokens, variables) and evaluate(tokens, variables)
    elif token == "or":
        return evaluate(tokens, variables) or evaluate(tokens, variables)
    elif token == "not":
        return not evaluate(tokens, variables)
    elif token == "ne":
        return evaluate(tokens, variables) != evaluate(tokens, variables)
    elif token == "(":
        condition = evaluate(tokens, variables)
        if not tokens or tokens.popleft() != ")":
            raise ValueError("Expected ')'")
        return condition
    elif token == "clear":
        print("\033[H\033[2J", end="")
        return None


        
    elif token == "number":
        return int(evaluate(tokens, variables))
    elif token == "string":
        return str(evaluate(tokens, variables))
    elif token == "exit":
        exit()
    elif token == "randint":
        return random.randint(evaluate(tokens, variables), evaluate(tokens, variables))
    else:
        if token in variables:
            return variables[token]
        if token.startswith('"') and token.endswith('"'):
            return token[1:-1]
        return int(token)
def readGroup(tokens, opening, closing):
    if not tokens or tokens.popleft() != opening:
        raise ValueError(f"Expected '{opening}'")

    group = deque()
    depth = 1

    while tokens:
        token = tokens.popleft()

        if token == opening:
            depth += 1
        elif token == closing:
            depth -= 1
            if depth == 0:
                return group

        group.append(token)

    raise ValueError(f"Expected '{closing}'")
def run(tokens, variables):
    while tokens:
        if tokens[0] == ";":
            tokens.popleft()

        elif tokens[0] == "while":
            tokens.popleft()
            condition_tokens = readGroup(tokens, "(", ")")
            body = readBlock(tokens)

            while True:
                condition = deque(["("])
                condition.extend(condition_tokens)
                condition.append(")")

                if not evaluate(condition, variables):
                    break

                run(deque(body), variables)

        elif tokens[0] == "(":
            condition = evaluate(tokens, variables)
            true_block = readBlock(tokens)
            false_block = readBlock(tokens)
            run(true_block if condition else false_block, variables)

        else:
            evaluate(tokens, variables)

def readBlock(tokens):
    return readGroup(tokens, "{", "}")


def run_source(source, input_fn=input):
    import builtins
    from contextlib import redirect_stdout
    from io import StringIO

    output = StringIO()
    tokens: deque[str] = deque(shlex.split(source, posix=False))
    original_input = builtins.input
    try:
        builtins.input = input_fn
        with redirect_stdout(output):
            run(tokens, {})
    finally:
        builtins.input = original_input
    return output.getvalue()


def main():
    if len(sys.argv) > 2:
        raise SystemExit("Usage: python lang.py <file.easy> or python lang.py")

    if len(sys.argv) == 2:
        code = Path(sys.argv[1]).read_text(encoding="utf-8")
        tokens: deque[str] = deque(shlex.split(code, posix=False))
        run(tokens, variables)
        return

    while True:
        try:
            code = input(">>> ")
        except EOFError:
            break
        if not code.strip():
            continue
        tokens: deque[str] = deque(shlex.split(code, posix=False))
        run(tokens, variables)


if __name__ == "__main__":
    main()