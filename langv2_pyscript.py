import asyncio
import ast
import json
import random
import re
from collections.abc import Awaitable, Callable
# pyrefly: ignore[missing-import]
from js import fetch


KEYWORDS = {
    "and", "or", "not", "if", "while", "show", "let",
    "add", "subtract", "multiply", "divide",
    "eq", "gt", "lt", "gte", "lte", "ne",
    "randint", "randfloat", "true", "false", "input",
    "clear", "exit", "endIf", "endWhile",
    "str", "int", "abs", "mod", "uppercase", "lowercase", "len", "neg",
    "isEven", "isOdd", "getChar", "substring", "isDigit", "isString",
    "wait", "list", "getItem", "setItem", "delItem", "appendItem",
    "insertItem", "dict", "getDictItem", "setDictItem", "delDictItem",
    "dictKeys", "dictValues", "inDict", "hasKey",
    "httpGet", "parseJson", "convList",
}
KEYWORD_USAGE = {
    "and": "and <expression1> <expression2>",
    "or": "or <expression1> <expression2>",
    "not": "not <expression>",
    "if": "if <condition> ... endIf",
    "while": "while <condition> ... endWhile",
    "show": "show <expression>",
    "let": "let <variable> <expression>",
    "add": "add <expression1> <expression2>",
    "subtract": "subtract <expression1> <expression2>",
    "multiply": "multiply <expression1> <expression2>",
    "divide": "divide <expression1> <expression2>",
    "eq": "eq <expression1> <expression2>",
    "gt": "gt <expression1> <expression2>",
    "lt": "lt <expression1> <expression2>",
    "gte": "gte <expression1> <expression2>",
    "lte": "lte <expression1> <expression2>",
    "ne": "ne <expression1> <expression2>",
    "randint": "randint <min> <max>",
    "randfloat": "randfloat <min> <max>",
    "true": "Boolean true value",
    "false": "Boolean false value",
    "input": "input",
    "clear": "clear",
    "exit": "exit",
    "str": "str <expression>",
    "int": "int <expression>",
    "abs": "abs <expression>",
    "mod": "mod <expression1> <expression2>",
    "uppercase": "uppercase <expression>",
    "lowercase": "lowercase <expression>",
    "len": "len <expression>",
    "neg": "neg <expression>",
    "isEven": "isEven <expression>",
    "isOdd": "isOdd <expression>",
    "getChar": "getChar <string> <index>",
    "substring": "substring <string> <start> <end>",
    "isDigit": "isDigit <string>",
    "isString": "isString <value>",
    "wait": "wait <seconds>",
    "list": "list <count> <item 1> ... <item n>",
    "getItem": "getItem <index> <list>",
    "setItem": "setItem <index> <list> <value>",
    "delItem": "delItem <index> <list>",
    "appendItem": "appendItem <list> <value>",
    "insertItem": "insertItem <index> <list> <value>",
    "dict": "dict <count> <key 1> <value 1> ...",
    "getDictItem": "getDictItem <dictionary> <key>",
    "setDictItem": "setDictItem <dictionary> <key> <value>",
    "delDictItem": "delDictItem <dictionary> <key>",
    "dictKeys": "dictKeys <dictionary>",
    "dictValues": "dictValues <dictionary>",
    "inDict": "inDict <key> <dictionary>",
    "hasKey": "hasKey <dictionary> <key>",
    "httpGet": "httpGet <url>",
    "parseJson": "parseJson <json string>",
    "convList": "convList <string>",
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
                raise ValueError(
                    f"Invalid variable name: {name}\nReserved for keyword {name} USAGE\n"
                    f"* {KEYWORD_USAGE.get(name, 'No usage available')}"
                )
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
        if token == "dict":
            count = await expression()
            if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                raise ValueError(f"Expected non-negative integer for dict count, got {count}")
            result = {}
            for _ in range(count):
                key = await expression()
                value = await expression()
                result[key] = value
            return result
        if token == "getDictItem":
            value = await expression()
            key = await expression()
            if not isinstance(value, dict):
                raise ValueError(f"Expected dictionary for getDictItem, got {value}")
            return value.get(key)
        if token == "setDictItem":
            value = await expression()
            key = await expression()
            item = await expression()
            if not isinstance(value, dict):
                raise ValueError(f"Expected dictionary for setDictItem, got {value}")
            value[key] = item
            return None
        if token == "delDictItem":
            value = await expression()
            key = await expression()
            if not isinstance(value, dict):
                raise ValueError(f"Expected dictionary for delDictItem, got {value}")
            if key in value:
                del value[key]
            return None
        if token == "dictKeys":
            value = await expression()
            if not isinstance(value, dict):
                raise ValueError(f"Expected dictionary for dictKeys, got {value}")
            return list(value.keys())
        if token == "dictValues":
            value = await expression()
            if not isinstance(value, dict):
                raise ValueError(f"Expected dictionary for dictValues, got {value}")
            return list(value.values())
        if token in ("inDict", "hasKey"):
            if token == "inDict":
                key = await expression()
                value = await expression()
            else:
                value = await expression()
                key = await expression()
            if not isinstance(value, dict):
                raise ValueError(f"Expected dictionary for {token}, got {value}")
            return key in value
        if token == "httpGet":
            url = await expression()
            if not isinstance(url, str):
                raise ValueError(f"Expected string URL for httpGet, got {url}")
            try:
                response = await fetch(url)
                if not response.ok:
                    raise ValueError(
                        f"Error fetching URL {url}: HTTP {response.status}"
                    )
                return await response.text()
            except Exception as error:
                if isinstance(error, ValueError):
                    raise
                raise ValueError(f"Error fetching URL {url}: {error}") from error
        if token == "parseJson":
            json_string = await expression()
            if not isinstance(json_string, str):
                raise ValueError(f"Expected string for parseJson, got {json_string}")
            try:
                return json.loads(json_string)
            except json.JSONDecodeError as error:
                raise ValueError(f"Error parsing JSON: {error}") from error
        if token == "convList":
            list_string = await expression()
            if not isinstance(list_string, str):
                raise ValueError(f"Expected string for convList, got {list_string}")
            try:
                value = ast.literal_eval(list_string)
            except (ValueError, SyntaxError) as error:
                raise ValueError(f"Error converting string to list: {error}") from error
            if not isinstance(value, list):
                raise ValueError(f"Expected a list string, got {list_string}")
            return value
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
    def __init__(self, max_steps: int = 10_000) -> None:
        self.variables: dict[str, object] = {}
        self.buffer: list[str] = []
        self.closed = False
        self.max_steps = max_steps

    async def submit_line(
        self,
        line: str,
        input_fn: InputFunction,
        output_fn: OutputFunction,
        max_steps: int | None = None,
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
                    max_steps=max_steps if max_steps is not None else self.max_steps,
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
