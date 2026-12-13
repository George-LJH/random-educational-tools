import sys
import ast
from typing import Any
import re
import os
import random
import readline
from pathlib import Path
import time
import urllib.request


WORD_DELIMS: list[str] = [
    "and", "or", "not", "if", "while", "show", "let",
    "add", "subtract", "multiply", "divide",
    "eq", "gt", "lt", "gte", "lte", "ne",
    "randint", "randfloat", "true", "false", "input",
    "clear", "exit", "while", "endIf", "endWhile",
    "str", "int", "abs", "mod", "uppercase", "lowercase", "len", "neg", "isEven", "isOdd",
    "getChar", "substring", "isDigit", "isString", "randfloat", "wait",
    "list", "getItem", "setItem", "delItem", "appendItem", "insertItem",
    "dict", "getDictItem", "setDictItem", "delDictItem", "dictKeys", "dictValues", "inDict", "hasKey",
    "httpGet", "parseJson", "convList"
]
KEYWORD_USAGE = {
    "and": "AND operator - Usage: and <expression1> <expression2>",
    "or": "OR operator - Usage: or <expression1> <expression2>",
    "not": "NOT operator - Usage: not <expression>",
    "if": "If statement - Usage: if <condition> ... endIf",
    "while": "While loop - Usage: while <condition> ... endWhile",
    "show": "Show text on screen - Usage: show <expression>",
    "let": "Assign Variable - Usage: let <variable> <expression>",
    "add": "Addition - Usage: add <expression1> <expression2>",
    "subtract": "Subtraction - Usage: subtract <expression1> <expression2>",
    "multiply": "Multiplication - Usage: multiply <expression1> <expression2>",
    "divide": "Division - Usage: divide <expression1> <expression2>",
    "eq": "Equality check - Usage: eq <expression1> <expression2>",
    "gt": "Greater than check - Usage: gt <expression1> <expression2>",
    "lt": "Less than check - Usage: lt <expression1> <expression2>",
    "gte": "Greater than or equal check - Usage: gte <expression1> <expression2>",
    "lte": "Less than or equal check - Usage: lte <expression1> <expression2>",
    "ne": "Not equal check - Usage: ne <expression1> <expression2>",
    "randint": "Random integer generation - Usage: randint <min> <max>",
    "randfloat": "Random float generation - Usage: randfloat <min> <max>",
    "true": "Boolean true value",
    "false": "Boolean false value",
    "input": "Get user input - Usage: input",
    "clear": "Clear the console - Usage: clear",
    "exit": "Exit the program - Usage: exit",
    "str": "Convert to string - Usage: str <expression>",
    "int": "Convert to integer - Usage: int <expression>",
    "abs": "Absolute value - Usage: abs <expression>",
    "mod": "Modulo operation - Usage: mod <expression1> <expression2>",
    "uppercase": "Convert string to uppercase - Usage: uppercase <expression>",
    "lowercase": "Convert string to lowercase - Usage: lowercase <expression>",
    "len": "Get length of a string or list - Usage: len <expression>",
    "neg": "Negate a number - Usage: neg <expression>",
    "isEven": "Check if number is even - Usage: isEven <expression>",
    "isOdd": "Check if number is odd - Usage: isOdd <expression>",
    "getChar": "Get character at index - Usage: getChar <string> <index>",
    "substring": "Get substring - Usage: substring <string> <start> <end>",
    "isDigit": "Check if string is a digit - Usage: isDigit <string>",
    "wait": "Wait for a specified number of seconds - Usage: wait <seconds>",
    "isString": "Check if value is a string - Usage: isString <value>",
    "list": "Create a list - Usage: list <number of elements> <element 1> ... <element n>",
    "getItem": "Get an item from a list - Usage: getItem <index> <list>",
    "setItem": "Set a list item - Usage: setItem <index> <list> <value>",
    "delItem": "Delete a list item - Usage: delItem <index> <list>",
    "appendItem": "Append an item to a list - Usage: appendItem <list> <value>",
    "insertItem": "Insert an item into a list - Usage: insertItem <index> <list> <value>",
    "dict": "Create a dictionary - Usage: dict <number of key-value pairs> <key 1> <value 1> ... <key n> <value n>",
    "getDictItem": "Get an item from a dictionary - Usage: getDictItem <dictionary> <key>",
    "setDictItem": "Set a dictionary item - Usage: setDictItem <dictionary> <key> <value>",
    "delDictItem": "Delete a dictionary item - Usage: delDictItem <dictionary> <key>",
    "dictKeys": "Get keys from a dictionary - Usage: dictKeys <dictionary>",
    "dictValues": "Get values from a dictionary - Usage: dictValues <dictionary>",
    "inDict": "Check if key is in dictionary - Usage: inDict <key> <dictionary>",
    "hasKey": "Check if dictionary has a key - Usage: hasKey <dictionary> <key>",
    "httpGet": "Get data from a REST API - Usage: httpGet <url>",
    "convList": "Convert a string to a list - Usage: convList <string>",
    "parseJson": "Parse JSON data - Usage: parseJson <json string>"
}
SYMBOL_DELIMS: list[Any] = []
KEEP_WHITESPACE = False

sorted_symbols = sorted(SYMBOL_DELIMS, key=len, reverse=True)

string_part = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
word_part = "|".join(rf"\b{re.escape(w)}\b" for w in WORD_DELIMS)
symbol_part = "|".join(re.escape(s) for s in sorted_symbols)

parts = [p for p in (string_part, word_part, symbol_part, r"\s") if p]
PATTERN = re.compile(f"({'|'.join(parts)})")


def tokenize(text):
    parts = [p for p in (string_part, word_part, symbol_part, r"\r?\n", r"\s") if p]
    PATTERN = re.compile(f"({'|'.join(parts)})")
    tokens = [t for t in PATTERN.split(text) if t]
    if not KEEP_WHITESPACE:
        tokens = [t for t in tokens if t in ("\n", "\r\n") or not t.isspace()]
    return tokens


def splitCommands(source):
    commands = []
    current = []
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


def hasOpenBlock(commands):
    blockEnds = {"if": "endIf", "while": "endWhile"}
    stack = []
    for command in commands:
        head = command[0]
        if head in blockEnds:
            stack.append(blockEnds[head])
        elif head in ("endIf", "endWhile"):
            if not stack or head != stack[-1]:
                raise ValueError(f"Unexpected {head}")
            stack.pop()
    return bool(stack)


def evaluate(tokens, cursor):
    if cursor[0] >= len(tokens):
        raise ValueError("Unexpected end of expression")
    token = tokens[cursor[0]]
    cursor[0] += 1
    if token == "show":
        return evaluate(tokens, cursor)
    elif token == "let":
        try:
            varName = tokens[cursor[0]]
            validateVariableName(varName)
        except ValueError as e:
            print(e, file=sys.stderr)
            sys.exit(1)

        varName = tokens[cursor[0]]
        cursor[0] += 1
        varValue = evaluate(tokens, cursor)
        variables[varName] = varValue
        return varValue
    elif token == "add":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 + num2
    elif token == "subtract":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 - num2
    elif token == "multiply":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 * num2
    elif token == "divide":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 / num2
    elif token == "eq":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 == num2
    elif token == "not":
        return not evaluate(tokens, cursor)
    elif token in variables:
        return variables[token]
    elif token == "true":
        return True
    elif token == "false":
        return False
    elif (token.startswith('"') and token.endswith('"')) or (token.startswith("'") and token.endswith("'")):
        return token[1:-1]
    elif token == "gt":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 > num2
    elif token == "lt":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 < num2
    elif token == "gte":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return int(num1) >= int(num2)
    elif token == "lte":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 <= num2
    elif token == "ne":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 != num2
    elif token == "and":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return bool(num1) and bool(num2)
    elif token == "or":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return bool(num1) or bool(num2)
    elif token == "input":
        return input()
    elif token == "clear":
        os.system('cls' if os.name == 'nt' else 'clear')
        return None
    elif token == "exit":
        exit()
    elif token == "randint":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return random.randint(int(num1), int(num2))
    elif token == "str":
        num = evaluate(tokens, cursor)
        return str(num)
    elif token == "int":
        string = evaluate(tokens, cursor)
        return int(string)
    elif token == "abs":
        num = evaluate(tokens, cursor)
        return abs(num)
    elif token == "mod":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return num1 % num2
    elif token == "uppercase":
        string = evaluate(tokens, cursor)
        return str(string).upper()
    elif token == "lowercase":
        string = evaluate(tokens, cursor)
        return str(string).lower()
    elif token == "len":
        value = evaluate(tokens, cursor)
        return len(value)
    elif token == "neg":
        num = evaluate(tokens, cursor)
        return -num
    elif token == "isEven":
        num = evaluate(tokens, cursor)
        return num % 2 == 0
    elif token == "isOdd":
        num = evaluate(tokens, cursor)
        return num % 2 != 0
    elif token == "getChar":
        string = evaluate(tokens, cursor)
        index = evaluate(tokens, cursor)
        return str(string)[int(index)]
    elif token == "substring":
        string = evaluate(tokens, cursor)
        start = evaluate(tokens, cursor)
        end = evaluate(tokens, cursor)
        return str(string)[int(start):int(end)]
    elif token == "isDigit":
        string = evaluate(tokens, cursor)
        return str(string).isdigit()
    elif token == "isString":
        string = evaluate(tokens, cursor)
        return isinstance(string, str)
    elif token == "randfloat":
        num1 = evaluate(tokens, cursor)
        num2 = evaluate(tokens, cursor)
        return random.uniform(float(num1), float(num2))
    elif token == "wait":
        seconds = evaluate(tokens, cursor)
        time.sleep(float(seconds))
        return None
    elif token == "list":
        count = evaluate(tokens, cursor)
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError(f"Expected non-negative integer for list count, got {count}")
        return [evaluate(tokens, cursor) for _ in range(count)]
    elif token == "getItem":
        index = evaluate(tokens, cursor)
        lst = evaluate(tokens, cursor)
        if not isinstance(lst, list):
            raise ValueError(f"Expected list for getItem, got {lst}")
        if not isinstance(index, int) or isinstance(index, bool):
            raise ValueError(f"Expected integer index for getItem, got {index}")
        if index < 0 or index >= len(lst):
            raise IndexError(f"Index {index} out of bounds for list of length {len(lst)}")
        return lst[index]
    elif token == "setItem":
        index = evaluate(tokens, cursor)
        lst = evaluate(tokens, cursor)
        value = evaluate(tokens, cursor)
        if not isinstance(lst, list):
            raise ValueError(f"Expected list for setItem, got {lst}")
        if not isinstance(index, int) or isinstance(index, bool):
            raise ValueError(f"Expected integer index for setItem, got {index}")
        if index < 0 or index >= len(lst):
            raise IndexError(f"Index {index} out of bounds for list of length {len(lst)}")
        lst[index] = value
        return None
    elif token == "delItem":
        index = evaluate(tokens, cursor)
        lst = evaluate(tokens, cursor)
        if not isinstance(lst, list):
            raise ValueError(f"Expected list for delItem, got {lst}")
        if not isinstance(index, int) or isinstance(index, bool):
            raise ValueError(f"Expected integer index for delItem, got {index}")
        if index < 0 or index >= len(lst):
            raise IndexError(f"Index {index} out of bounds for list of length {len(lst)}")
        del lst[index]
        return None
    elif token == "appendItem":
        lst = evaluate(tokens, cursor)
        value = evaluate(tokens, cursor)
        if not isinstance(lst, list):
            raise ValueError(f"Expected list for appendItem, got {lst}")
        lst.append(value)
        return None
    elif token == "insertItem":
        index = evaluate(tokens, cursor)
        lst = evaluate(tokens, cursor)
        value = evaluate(tokens, cursor)
        if not isinstance(lst, list):
            raise ValueError(f"Expected list for insertItem, got {lst}")
        if not isinstance(index, int) or isinstance(index, bool):
            raise ValueError(f"Expected integer index for insertItem, got {index}")
        if index < 0 or index > len(lst):
            raise IndexError(f"Index {index} out of bounds for list of length {len(lst)}")
        lst.insert(index, value)
        return None
    elif token == "dict":
        count = evaluate(tokens, cursor)
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError(f"Expected non-negative integer for dict count, got {count}")
        result_dict: dict[Any, Any] = {}
        for _ in range(count):
            key = evaluate(tokens, cursor)
            value = evaluate(tokens, cursor)
            result_dict[key] = value
        return result_dict
    elif token == "getDictItem":
        dct = evaluate(tokens, cursor)
        key = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for getDictItem, got {dct}")
        return dct.get(key, None)
    elif token == "setDictItem":
        dct = evaluate(tokens, cursor)
        key = evaluate(tokens, cursor)
        value = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for setDictItem, got {dct}")
        dct[key] = value
        return None
    elif token == "delDictItem":
        dct = evaluate(tokens, cursor)
        key = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for delDictItem, got {dct}")
        if key in dct:
            del dct[key]
        return None
    elif token == "dictKeys":
        dct = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for dictKeys, got {dct}")
        return list(dct.keys())
    elif token == "dictValues":
        dct = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for dictValues, got {dct}")
        return list(dct.values())
    elif token == "inDict":
        key = evaluate(tokens, cursor)
        dct = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for inDict, got {dct}")
        return key in dct
    elif token == "hasKey":
        dct = evaluate(tokens, cursor)
        key = evaluate(tokens, cursor)
        if not isinstance(dct, dict):
            raise ValueError(f"Expected dictionary for hasKey, got {dct}")
        return key in dct
    elif token == "httpGet":
        url = evaluate(tokens, cursor)
        if not isinstance(url, str):
            raise ValueError(f"Expected string URL for httpGet, got {url}")
        try:
            with urllib.request.urlopen(url) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            raise ValueError(f"Error fetching URL {url}: {e}")
    elif token == "parseJson":
        json_string = evaluate(tokens, cursor)
        if not isinstance(json_string, str):
            raise ValueError(f"Expected string for parseJson, got {json_string}")
        try:
            import json
            return json.loads(json_string)
        except json.JSONDecodeError as e:
            raise ValueError(f"Error parsing JSON: {e}")
    elif token == "convList":
        list_string = evaluate(tokens, cursor)
        if not isinstance(list_string, str):
            raise ValueError(f"Expected string for convList, got {list_string}")
        try:
            value = ast.literal_eval(list_string)
        except (ValueError, SyntaxError) as e:
            raise ValueError(f"Error converting string to list: {e}")
        if not isinstance(value, list):
            raise ValueError(f"Expected a list string, got {list_string}")
        return value
    else:
        try:
            return variables[token]
        except KeyError:
            try:
                return int(token)
            except ValueError:
                raise ValueError(f"Unknown value: {token}")
def validateVariableName(varName):
    global WORD_DELIMS, KEYWORD_USAGE
    if varName in WORD_DELIMS:
        raise ValueError(f"Invalid variable name: {varName}\nReserved for keyword {varName} USAGE\n* {KEYWORD_USAGE.get(varName, 'No usage available')}") 

variables: dict[Any, Any] = {}

def REPL():
    print("Welcome to the REPL. Type 'exit' to exit.")
    buffer = []
    while True:
        try:
            user_input = input("... " if buffer else "> ")
            if not buffer and user_input.strip().lower() == "exit":
                break
            buffer.append(user_input)
            commands = splitCommands("\n".join(buffer))
            if hasOpenBlock(commands):
                continue
            if len(commands) == 1 and commands[0][0] not in ("if", "while"):
                result = evaluate(commands[0], [0])
                if result is not None:
                    print(result)
            else:
                runCommands(commands)
            buffer.clear()
        except Exception as error:
            print(f"Error: {error}")
            buffer.clear()

if len(sys.argv) == 1:
    codeInput = ""
elif len(sys.argv) != 2:
    print("Usage: python langv2.py <file.easy>")
    sys.exit(2)
elif sys.argv[1] == "--help":
    for i in KEYWORD_USAGE:
        print(f"{i}: {KEYWORD_USAGE[i]}")
    sys.exit(0)
else:
    codeInput = Path(sys.argv[1]).read_text("utf-8")


commands = splitCommands(codeInput)


def findBlockEnd(commands, startIndex):
    blockEnds = {"if": "endIf", "while": "endWhile"}
    stack = [blockEnds[commands[startIndex][0]]]

    for position in range(startIndex + 1, len(commands)):
        head = commands[position][0]

        if head in blockEnds:
            stack.append(blockEnds[head])
        elif head in ("endIf", "endWhile"):
            if head != stack[-1]:
                raise ValueError(f"Unexpected {head}")
            stack.pop()
            if not stack:
                return position

    raise ValueError(f"Missing {stack[-1]}")


def runCommands(commands, startIndex=0, stopIndex=None):
    if stopIndex is None:
        stopIndex = len(commands)

    index = startIndex
    while index < stopIndex:
        command = commands[index]
        head = command[0]

        if head in ("if", "while"):
            endIndex = findBlockEnd(commands, index)
            bodyStart = index + 1

            if head == "if":
                if evaluate(command[1:], [0]):
                    runCommands(commands, bodyStart, endIndex)
            else:
                while evaluate(command[1:], [0]):
                    runCommands(commands, bodyStart, endIndex)

            index = endIndex + 1
        else:
            result = evaluate(command, [0])
            if head == "show" and result is not None:
                print(result)
            index += 1


if len(sys.argv) == 1:
    REPL()
else:
    runCommands(commands)
