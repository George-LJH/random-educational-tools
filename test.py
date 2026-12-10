import re

# 1. Define your delimiters in plain, readable lists
WORD_DELIMS = ["and", "or", "not", "if", "else", "while", "show"]
SYMBOL_DELIMS = ["==", "!=", "<=", ">=", "->", ",", "!", ":", "+", "=", "."]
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
  tokens = [t for t in PATTERN.split(text) if t]
  if not KEEP_WHITESPACE:
    tokens = [t for t in tokens if not t.isspace()]
  return tokens
def evaluate(tokens, index):
    token = tokens[index]
    if token == "show":
        if tokens[index+1] in variables:
            return variables[tokens[index+1]]
        else:
            try:
                token = int(tokens[index+1])
            except ValueError:
                token = tokens[index+1][1:-1]
            return token
    if token == "let":
        var_name = tokens[index+1]
        var_value = tokens[index+2]
        if var_value.isdigit():
            variables[var_name] = int(var_value)
        else:
            variables[var_name] = var_value[1:-1]
    if token == "add":
        num1 = tokens[index+1]
        num2 = tokens[index+2]
        return int(num1) + int(num2)
    

variables = {}
codeInput = """
show "Hello World"
show 42
let greeting "Hello, World!"
show greeting
let number add 1 1
show number
show add 1 1
"""
# print(tokenize(code))
index = 0
code = tokenize(codeInput)
while index < len(code):
    result = evaluate(code, index)
    if result is not None:
        print(result)
    index += 1
# print(variables)