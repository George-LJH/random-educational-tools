from typing import Any
import re
import os
import random 

# 1. Define your delimiters in plain, readable lists
WORD_DELIMS: list[str] = [
    "and", "or", "not", "if", "else", "while", "show", "let",
    "add", "subtract", "multiply", "divide",
    "eq", "gt", "lt", "gte", "lte", "ne",
    "randint", "end", "true", "false", "input",
    "clear", "exit", "while", "endIf", "endWhile",
    "str", "int", "abs", "mod", "uppercase", "lowercase"
]
SYMBOL_DELIMS: list[str] = ["==", "!=", "<=", ">=", "->", ",", "!", ":", "+", "=", "."]
SYMBOL_DELIMS: list[Any] = []
KEEP_WHITESPACE = False  # Set to True if you want spaces/newlines kept

# 2. Build the regex parts safely
sorted_symbols = sorted(SYMBOL_DELIMS, key=len, reverse=True)

# Matches "..." or '...' including escaped quotes like \" or \'
string_part = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
word_part = "|".join(rf"\b{re.escape(w)}\b" for w in WORD_DELIMS)
symbol_part = "|".join(re.escape(s) for s in sorted_symbols)

# Order matters: string_part MUST come first!
parts = [p for p in (string_part, word_part, symbol_part, r"\s") if p]
PATTERN = re.compile(f"({'|'.join(parts)})")


def tokenize(text):
    parts = [p for p in (string_part, word_part, symbol_part, r"\r?\n", r"\s") if p]
    PATTERN = re.compile(f"({'|'.join(parts)})")
    tokens = [t for t in PATTERN.split(text) if t]
    if not KEEP_WHITESPACE:
        tokens = [t for t in tokens if t in ("\n", "\r\n") or not t.isspace()]
    return tokens
def evaluate(tokens, cursor):
    if cursor[0] >= len(tokens):
        raise ValueError("Unexpected end of expression")
    token = tokens[cursor[0]]
    cursor[0] += 1
    if token == "show":
        return evaluate(tokens, cursor)
    elif token == "let":
        var_name = tokens[cursor[0]]
        cursor[0] += 1
        var_value = evaluate(tokens, cursor)
        variables[var_name] = var_value
        return var_value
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
        return len(str(value))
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
        
    else:
        try:
            return variables[token]
        except KeyError:
            try:
                return int(token)
            except ValueError:
                raise ValueError(f"Unknown value: {token}")
    
    
    

variables: dict[Any, Any] = {}
codeInput = """
let answer randint 1 100
let min 0
let max 100
let guess -1
while not eq guess answer
    show add add add "Input a number from " str min " to " str max
    let guess int input
    if gt guess answer
        let max guess
    endIf
    if lt guess answer
        let min guess
    endIf
endWhile
"""
code = tokenize(codeInput)




commands = []
current = []


for token in code:
    if token in ("\n", "\r\n"):
        if current:
            commands.append(current)
            current = []
    else:
        current.append(token)
if current:
    commands.append(current)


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


runCommands(commands)