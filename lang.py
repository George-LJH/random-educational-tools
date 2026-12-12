from typing import Any
from collections import deque
import asyncio
import inspect
import shlex
from pathlib import Path
import sys
import random

variables: dict[Any, Any] = {}


async def evaluate(tokens, variables, input_fn=input):
    token = tokens.popleft()
    if token == "let":
        name = tokens.popleft()
        value = await evaluate(tokens, variables, input_fn)
        variables[name] = value
        return value
    elif token == "show":
        val = await evaluate(tokens, variables, input_fn)
        print(val)
        return val
    elif token == "add":
        return await evaluate(tokens, variables, input_fn) + await evaluate(tokens, variables, input_fn)
    elif token == "divide":
        return await evaluate(tokens, variables, input_fn) / await evaluate(tokens, variables, input_fn)
    elif token == "subtract":
        return await evaluate(tokens, variables, input_fn) - await evaluate(tokens, variables, input_fn)
    elif token == "multiply":
        return await evaluate(tokens, variables, input_fn) * await evaluate(tokens, variables, input_fn)
    elif token == "input":
        value = input_fn()
        return await value if inspect.isawaitable(value) else value
    elif token == "gt":
        return await evaluate(tokens, variables, input_fn) > await evaluate(tokens, variables, input_fn)
    elif token == "lt":
        return await evaluate(tokens, variables, input_fn) < await evaluate(tokens, variables, input_fn)
    elif token == "eq":
        return await evaluate(tokens, variables, input_fn) == await evaluate(tokens, variables, input_fn)
    elif token == "gte":
        return await evaluate(tokens, variables, input_fn) >= await evaluate(tokens, variables, input_fn)
    elif token == "lte":
        return await evaluate(tokens, variables, input_fn) <= await evaluate(tokens, variables, input_fn)
    elif token == "and":
        return await evaluate(tokens, variables, input_fn) and await evaluate(tokens, variables, input_fn)
    elif token == "or":
        return await evaluate(tokens, variables, input_fn) or await evaluate(tokens, variables, input_fn)
    elif token == "not":
        return not await evaluate(tokens, variables, input_fn)
    elif token == "ne":
        return await evaluate(tokens, variables, input_fn) != await evaluate(tokens, variables, input_fn)
    elif token == "(":
        condition = await evaluate(tokens, variables, input_fn)
        if not tokens or tokens.popleft() != ")":
            raise ValueError("Expected ')'")
        return condition
    elif token == "clear":
        print("\033[H\033[2J", end="")
        return None


        
    elif token == "number":
        return int(await evaluate(tokens, variables, input_fn))
    elif token == "string":
        return str(await evaluate(tokens, variables, input_fn))
    elif token == "exit":
        exit()
    elif token == "randint":
        return random.randint(
            await evaluate(tokens, variables, input_fn),
            await evaluate(tokens, variables, input_fn),
        )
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
async def run(tokens, variables, input_fn=input):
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

                if not await evaluate(condition, variables, input_fn):
                    break

                await run(deque(body), variables, input_fn)

        elif tokens[0] == "(":
            condition = await evaluate(tokens, variables, input_fn)
            true_block = readBlock(tokens)
            false_block = readBlock(tokens)
            await run(true_block if condition else false_block, variables, input_fn)

        else:
            await evaluate(tokens, variables, input_fn)

def readBlock(tokens):
    return readGroup(tokens, "{", "}")


class OutputCapture:
    def __init__(self, output_fn):
        from io import StringIO

        self.buffer = StringIO()
        self.output_fn = output_fn

    def write(self, text):
        self.buffer.write(text)
        if self.output_fn is not None:
            self.output_fn(text)
        return len(text)

    def flush(self):
        pass


async def run_source(source, input_fn=input, output_fn=None):
    from contextlib import redirect_stdout

    output = OutputCapture(output_fn)
    tokens: deque[str] = deque(shlex.split(source, posix=False))
    with redirect_stdout(output):
        await run(tokens, {}, input_fn)
    return output.buffer.getvalue()


async def main():
    if len(sys.argv) == 1:
        import runpy

        runpy.run_path(
            str(Path(__file__).with_name("langv2_repl.py")),
            run_name="__main__",
        )
        return

    if len(sys.argv) > 2:
        raise SystemExit("Usage: python lang.py <file.easy> or python lang.py")

    if len(sys.argv) == 2:
        code = Path(sys.argv[1]).read_text(encoding="utf-8")
        tokens: deque[str] = deque(shlex.split(code, posix=False))
        await run(tokens, variables)
        return

    while True:
        try:
            code = input(">>> ")
        except EOFError:
            break
        if not code.strip():
            continue
        tokens: deque[str] = deque(shlex.split(code, posix=False))
        await run(tokens, variables)


if __name__ == "__main__":
    asyncio.run(main())