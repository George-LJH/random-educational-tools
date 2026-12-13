import asyncio
import random
import re
from collections.abc import Awaitable, Callable


KEYWORDS = {
    "and", "or", "not", "if", "while", "show", "let",
    "add", "subtract", "multiply", "divide",
    "eq", "gt", "lt", "gte", "lte", "ne",
    "randint", "randfloat", "true", "false", "input",
    "clear", "exit", "endIf", "endWhile",
    "str", "int", "abs", "mod", "uppercase", "lowercase", "len", "neg",
    "isEven", "isOdd", "getChar", "substring", "isDigit", "isString",
    "wait", "list", "getItem", "setItem", "delItem", "appendItem",
    "insertItem",
}
STRING_PATTERN = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
TOKEN_PATTERN = re.compile(
    "("
    + "|".join(
        [
            STRING_PATTERN,
            *(rf"\b{re.escape(keyword)}\b" for keyword in sorted(KEYWORDS, key=len, reverse=True)),
            r"\r?\n",
            r"\s",
        ]
    )
    + ")"
)

InputFunction = Callable[[], Awaitable[str]]
OutputFunction = Callable[[str], None]


class ProgramExit(Exception):
    pass


def tokenize(source: str) -> list[str]:
    return [
        token
        for token in TOKEN_PATTERN.split(source)
        if token and (token in ("\n", "\r\n") or not token.isspace())
    ]


def split_commands(source: str) -> list[list[str]]:
    commands: list[list[str]] = []
    current: list[str] = []
    for token in tokenize(source):
        if token in ("\n", "\r\n"):
            if current:
                commands.append(current)
                current = []
        else:
            current.append(token)
    if current:
        commands.append(current)
    return commands


def find_block_end(commands: list[list[str]], start: int) -> int:
    block_ends = {"if": "endIf", "while": "endWhile"}
    stack = [block_ends[commands[start][0]]]

    for position in range(start + 1, len(commands)):
        head = commands[position][0]
        if head in block_ends:
            stack.append(block_ends[head])
        elif head in ("endIf", "endWhile"):
            if head != stack[-1]:
                raise ValueError(f"Unexpected {head}")
            stack.pop()
            if not stack:
                return position

    raise ValueError(f"Missing {stack[-1]}")


async def evaluate(
    tokens: list[str],
    variables: dict[str, object],
    input_fn: InputFunction,
    output_fn: OutputFunction,
) -> object:
    cursor = [0]

    async def expression() -> object:
        if cursor[0] >= len(tokens):
            raise ValueError("Unexpected end of expression")
        token = tokens[cursor[0]]
        cursor[0] += 1

        if token == "show":
            return await expression()
        if token == "let":
            if cursor[0] >= len(tokens):
                raise ValueError("Expected a variable name after let")
            name = tokens[cursor[0]]
            cursor[0] += 1
            if name in KEYWORDS:
                raise ValueError(f"Invalid variable name: {name} is reserved")
            variables[name] = await expression()
            return variables[name]
        if token in ("add", "subtract", "multiply", "divide", "eq", "gt", "lt", "gte", "lte", "ne", "and", "or", "mod"):
            left = await expression()
            right = await expression()
            if token == "add":
                return left + right
            if token == "subtract":
                return left - right
            if token == "multiply":
                return left * right
            if token == "divide":
                return left / right
            if token == "eq":
                return left == right
            if token == "gt":
                return left > right
            if token == "lt":
                return left < right
            if token == "gte":
                return left >= right
            if token == "lte":
                return left <= right
            if token == "ne":
                return left != right
            if token == "and":
                return bool(left) and bool(right)
            if token == "or":
                return bool(left) or bool(right)
            return left % right
        if token == "not":
            return not await expression()
        if token in variables:
            return variables[token]
        if token == "true":
            return True
        if token == "false":
            return False
        if (token.startswith('"') and token.endswith('"')) or (
            token.startswith("'") and token.endswith("'")
        ):
            return token[1:-1]
        if token == "input":
            return await input_fn()
        if token == "clear":
            output_fn("\x1b[2J\x1b[H")
            return None
        if token == "exit":
            raise ProgramExit
        if token == "randint":
            return random.randint(int(await expression()), int(await expression()))
        if token == "randfloat":
            return random.uniform(float(await expression()), float(await expression()))
        if token == "str":
            return str(await expression())
        if token == "int":
            return int(await expression())
        if token == "abs":
            return abs(await expression())
        if token == "uppercase":
            return str(await expression()).upper()
        if token == "lowercase":
            return str(await expression()).lower()
        if token == "len":
            return len(await expression())
        if token == "neg":
            return -(await expression())
        if token == "isEven":
            return (await expression()) % 2 == 0
        if token == "isOdd":
            return (await expression()) % 2 != 0
        if token == "getChar":
            value = str(await expression())
            index = int(await expression())
            return value[index]
        if token == "substring":
            value = str(await expression())
            start = int(await expression())
            end = int(await expression())
            return value[start:end]
        if token == "isDigit":
            return str(await expression()).isdigit()
        if token == "isString":
            return isinstance(await expression(), str)
        if token == "wait":
            await asyncio.sleep(float(await expression()))
            return None
        if token == "list":
            count = await expression()
            if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                raise ValueError(f"Expected non-negative integer for list count, got {count}")
            return [await expression() for _ in range(count)]
        if token == "getItem":
            index = await expression()
            value = await expression()
            if not isinstance(value, list):
                raise ValueError(f"Expected list for getItem, got {value}")
            if not isinstance(index, int) or isinstance(index, bool):
                raise ValueError(f"Expected integer index for getItem, got {index}")
            if index < 0 or index >= len(value):
                raise IndexError(f"Index {index} out of bounds for list of length {len(value)}")
            return value[index]
        if token == "setItem":
            index = await expression()
            value = await expression()
            item = await expression()
            if not isinstance(value, list):
                raise ValueError(f"Expected list for setItem, got {value}")
            if not isinstance(index, int) or isinstance(index, bool):
                raise ValueError(f"Expected integer index for setItem, got {index}")
            if index < 0 or index >= len(value):
                raise IndexError(f"Index {index} out of bounds for list of length {len(value)}")
            value[index] = item
            return None
        if token == "delItem":
            index = await expression()
            value = await expression()
            if not isinstance(value, list):
                raise ValueError(f"Expected list for delItem, got {value}")
            if not isinstance(index, int) or isinstance(index, bool):
                raise ValueError(f"Expected integer index for delItem, got {index}")
            if index < 0 or index >= len(value):
                raise IndexError(f"Index {index} out of bounds for list of length {len(value)}")
            del value[index]
            return None
        if token == "appendItem":
            value = await expression()
            item = await expression()
            if not isinstance(value, list):
                raise ValueError(f"Expected list for appendItem, got {value}")
            value.append(item)
            return None
        if token == "insertItem":
            index = await expression()
            value = await expression()
            item = await expression()
            if not isinstance(value, list):
                raise ValueError(f"Expected list for insertItem, got {value}")
            if not isinstance(index, int) or isinstance(index, bool):
                raise ValueError(f"Expected integer index for insertItem, got {index}")
            if index < 0 or index > len(value):
                raise IndexError(f"Index {index} out of bounds for list of length {len(value)}")
            value.insert(index, item)
            return None
        try:
            return int(token)
        except ValueError as error:
            raise ValueError(f"Unknown value: {token}") from error

    return await expression()


async def run_source(
    source: str,
    input_fn: InputFunction,
    output_fn: OutputFunction,
    max_steps: int = 10_000,
    variables: dict[str, object] | None = None,
) -> None:
    commands = split_commands(source)
    if variables is None:
        variables = {}
    steps = 0

    async def run_commands(start: int = 0, stop: int | None = None) -> None:
        nonlocal steps
        if stop is None:
            stop = len(commands)

        index = start
        while index < stop:
            steps += 1
            if steps > max_steps:
                raise RuntimeError(f"Program stopped after {max_steps} commands")
            await asyncio.sleep(0)

            command = commands[index]
            head = command[0]
            if head in ("if", "while"):
                end_index = find_block_end(commands, index)
                body_start = index + 1
                if head == "if":
                    if await evaluate(command[1:], variables, input_fn, output_fn):
                        await run_commands(body_start, end_index)
                else:
                    while await evaluate(command[1:], variables, input_fn, output_fn):
                        steps += 1
                        if steps > max_steps:
                            raise RuntimeError(f"Program stopped after {max_steps} commands")
                        await asyncio.sleep(0)
                        await run_commands(body_start, end_index)
                index = end_index + 1
                continue

            result = await evaluate(command, variables, input_fn, output_fn)
            if head == "show" and result is not None:
                output_fn(f"{result}\n")
            index += 1

    try:
        await run_commands()
    except ProgramExit:
        return


class ReplSession:
    def __init__(self) -> None:
        self.variables: dict[str, object] = {}
        self.buffer: list[str] = []
        self.closed = False

    async def submit_line(
        self,
        line: str,
        input_fn: InputFunction,
        output_fn: OutputFunction,
    ) -> bool:
        if self.closed:
            return True

        self.buffer.append(line)
        try:
            source = "\n".join(self.buffer)
            commands = split_commands(source)
            block_ends = {"if": "endIf", "while": "endWhile"}
            stack: list[str] = []
            for command in commands:
                head = command[0]
                if head in block_ends:
                    stack.append(block_ends[head])
                elif head in ("endIf", "endWhile"):
                    if not stack or head != stack[-1]:
                        raise ValueError(f"Unexpected {head}")
                    stack.pop()

            if stack:
                return False

            if len(commands) == 1 and commands[0][0] not in ("if", "while"):
                result = await evaluate(
                    commands[0], self.variables, input_fn, output_fn
                )
                if result is not None:
                    output_fn(f"{result}\n")
            elif commands:
                await run_source(
                    source,
                    input_fn,
                    output_fn,
                    variables=self.variables,
                )
        except ProgramExit:
            self.closed = True
            output_fn("REPL exited.\n")
        except Exception:
            self.buffer.clear()
            raise

        self.buffer.clear()
        return True
