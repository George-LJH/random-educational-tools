from collections import deque
import shlex


code = '''
show "Select a operation: add, subtract, multiply, divide" ;
let operation input ;
show "Enter first number" ;
let num1 input ;
show "Enter second number" ;
let num2 input ; 
( eq operation "add" ) {
show add number num1 number num2 ; 
let operation "none" ;
} { }
( eq operation "subtract" ) {
show subtract number num1 number num2 ;
let operation "none" ;
} { }
( eq operation "multiply" ) {
show multiply number num1 number num2 ;
let operation "none" ;
} { }
( eq operation "divide" ) {
show divide number num1 number num2 ;
let operation "none" ;
} { }
( eq operation "none" ) {
show "Invalid Operation" ;
} { }
'''
variables = {}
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
    elif token == "{":
        while tokens and tokens[0] != "}":
            if token[0] == ";":
                tokens.popleft()
            else:
                evaluate(tokens, variables)
        if not tokens:
            tokens.popleft()

        
    elif token == "number":
        return int(evaluate(tokens, variables))
    elif token == "string":
        return str(evaluate(tokens, variables))
    else:
        if token in variables:
            return variables[token]
        if token.startswith('"') and token.endswith('"'):
            return token[1:-1]
        return int(token)
def readBlock(tokens):
    if not tokens or tokens.popleft() != "{":
        raise ValueError("Expected '{'")
    block = deque()
    while tokens and tokens [0] != "}":
        block.append(tokens.popleft())
    if not tokens:
        raise ValueError("Expected '}'")
    tokens.popleft()
    return block

tokens: deque[str] = deque(shlex.split(code, posix=False))

while tokens:
    if tokens[0] == ";":
        tokens.popleft()
    elif tokens[0] == "(":
        condition = evaluate(tokens, variables)
        trueBlock = readBlock(tokens)
        falseBlock = readBlock(tokens)
        block = trueBlock if condition else falseBlock
        while block:
            if block[0] == ";":
                block.popleft()
            else:
                evaluate(block, variables)
    else:
        evaluate(tokens, variables)