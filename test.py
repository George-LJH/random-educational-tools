from typing import Any
import re
import os

# 1. Define your delimiters in plain, readable lists
WORD_DELIMS: list[str] = [
    "and", "or", "not", "if", "else", "while", "show", "let",
    "add", "subtract", "multiply", "divide",
    "eq", "gt", "lt", "gte", "lte", "ne",
    "end", "true", "false", "input", "clear", "exit", "while", 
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
def evaluate(tokens, index):
    token = tokens[index]
    if token == "show":
        name = tokens[index+1]
        if name in WORD_DELIMS or name in SYMBOL_DELIMS:
            return evaluate(tokens, index+1)
        if tokens[index+1] in variables:
            return variables[tokens[index+1]]

        else:
            try:
                token = int(tokens[index+1])
            except ValueError:
                token = tokens[index+1][1:-1]
            return token
    elif token == "let":
        var_name = tokens[index+1]
        var_value = tokens[index+2]
        if var_value in WORD_DELIMS or var_value in SYMBOL_DELIMS:
            var_value = evaluate(tokens, index+2)
            variables[var_name] = var_value
        if isinstance(var_value, str):
            if var_value.isdigit():
                variables[var_name] = int(var_value)
            else:
                variables[var_name] = var_value[1:-1]
    elif token == "add":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) + int(num2)
    elif token == "subtract":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) - int(num2)
    elif token == "multiply":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) * int(num2)
    elif token == "divide":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) / int(num2)
    elif token == "eq":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) == int(num2)
    elif token == "not":
        return not evaluate(tokens, index+1)
    elif token in variables:
        return variables[token]
    elif token == "true":
        return True
    elif token == "false":
        return False
    elif (token.startswith('"') and token.endswith('"')) or (token.startswith("'") and token.endswith("'")):
        return token[1:-1]
    elif token == "gt":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) > int(num2)
    elif token == "lt":
        num1 = evaluate(tokens, index + 1)
        num2 = evaluate(tokens, index + 2)
        return int(num1) < int(num2)
    elif token == "gte":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) >= int(num2)
    elif token == "lte":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) <= int(num2)
    elif token == "ne":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return int(num1) != int(num2)
    elif token == "and":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return bool(num1) and bool(num2)
    elif token == "or":
        num1 = evaluate(tokens, index+1)
        num2 = evaluate(tokens, index+2)
        return bool(num1) or bool(num2)
    elif token == "input":
        return input()
    elif token == "clear":
        os.system('cls' if os.name == 'nt' else 'clear')
        return None
    elif token == "exit":
        exit()
    elif token == "while":
        condition = evaluate(tokens, index+1)
        return condition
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
clear
let x 10
show "Input a number"
let y input
if gt y x
    show "y is greater than x"
end
if lt y x
    show "y is less than x"
end
"""
codeInput = """
let x input
if gt x 10
    show "x is greater than 10"
end
if lt x 10
    show "x is less than 10"
end
if eq x 10
    show "x is equal to 10"
end
let x add x 1
show "X plus 1 is: "
show x
"""
code = tokenize(codeInput)
# print(tokenize(codeInput))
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
index = 0
while index < len(commands):
    command = commands[index]
    if command[0] == "if":
        condition = evaluate(command[1:], 0)
        if condition:
            while commands[index + 1][0] != "end":
                result = evaluate(commands[index+1], 0)
                if result is not None:
                    print(result)
                index += 1
        else:
            while commands[index + 1][0] != "end":
                index += 1
    else:
        if "end" not in command:
            result = evaluate(command, 0)
            if result is not None:
                print(result)
    # if command[0] == "end":
    #     condition = evaluate(command, 0)
    index += 1