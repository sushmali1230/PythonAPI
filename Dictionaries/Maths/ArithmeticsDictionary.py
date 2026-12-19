"""Comprehensive arithmetic operations dictionary and safe calculation engine."""

import ast
import math
import operator
import re

OPERATIONS = {
    "addition": {
        "name": "addition",
        "symbol": "+",
        "arity": 2,
        "keywords": ["add", "plus", "sum", "addition", "total", "added to", "increase by"],
        "description": "Combines two numbers to find their total value.",
        "formula": "a + b",
        "example": "5 + 3 = 8",
        "edge_cases": "Adding zero leaves a number unchanged (identity property).",
    },
    "subtraction": {
        "name": "subtraction",
        "symbol": "-",
        "arity": 2,
        "keywords": [
            "subtract", "minus", "difference", "subtraction",
            "take away", "less", "decreased by",
        ],
        "description": "Finds the difference by removing the second number from the first.",
        "formula": "a - b",
        "example": "10 - 4 = 6",
        "edge_cases": "Subtraction is not commutative: a - b differs from b - a when a != b.",
    },
    "multiplication": {
        "name": "multiplication",
        "symbol": "*",
        "arity": 2,
        "keywords": ["multiply", "times", "product", "multiplication", "multiplied by"],
        "description": "Repeatedly adds a number to find the product of two numbers.",
        "formula": "a * b",
        "example": "6 * 7 = 42",
        "edge_cases": "Multiplying by zero gives zero; multiplying by one leaves the value unchanged.",
    },
    "division": {
        "name": "division",
        "symbol": "/",
        "arity": 2,
        "keywords": ["divide", "divided by", "quotient", "division", "over"],
        "description": "Splits the first number into equal parts determined by the second number.",
        "formula": "a / b",
        "example": "20 / 4 = 5",
        "edge_cases": "Division by zero is undefined.",
    },
    "floor_division": {
        "name": "floor_division",
        "symbol": "//",
        "arity": 2,
        "keywords": ["floor divide", "floor division", "integer division", "integer divide"],
        "description": "Divides two numbers and rounds the quotient down to the nearest whole number.",
        "formula": "a // b",
        "example": "7 // 2 = 3",
        "edge_cases": "Floor division by zero is undefined.",
    },
    "modulo": {
        "name": "modulo",
        "symbol": "%",
        "arity": 2,
        "keywords": ["mod", "modulo", "modulus", "remainder"],
        "description": "Returns the remainder after dividing the first number by the second.",
        "formula": "a % b",
        "example": "10 % 3 = 1",
        "edge_cases": "Modulo by zero is undefined.",
    },
    "exponentiation": {
        "name": "exponentiation",
        "symbol": "**",
        "arity": 2,
        "keywords": [
            "power", "exponent", "exponentiation", "raised to",
            "to the power of", "squared", "cubed",
        ],
        "description": "Multiplies the base number by itself as many times as the exponent specifies.",
        "formula": "a ** b",
        "example": "2 ** 5 = 32",
        "edge_cases": "Any non-zero number raised to the power of 0 equals 1.",
    },
    "square_root": {
        "name": "square_root",
        "symbol": "√",
        "arity": 1,
        "keywords": ["sqrt", "square root"],
        "description": "Finds a non-negative number that produces the input when multiplied by itself.",
        "formula": "√a",
        "example": "√25 = 5",
        "edge_cases": "Square root of a negative number is not a real number.",
    },
    "cube_root": {
        "name": "cube_root",
        "symbol": "∛",
        "arity": 1,
        "keywords": ["cbrt", "cube root"],
        "description": "Finds a number that produces the input when multiplied by itself three times.",
        "formula": "∛a",
        "example": "∛27 = 3",
        "edge_cases": "Defined for all real numbers, including negative values.",
    },
    "percentage": {
        "name": "percentage",
        "symbol": "% of",
        "arity": 2,
        "keywords": ["percent of", "percentage of", "percent", "percentage"],
        "description": "Calculates a portion of a number expressed as a fraction out of 100.",
        "formula": "(a / 100) * b",
        "example": "20% of 150 = 30",
        "edge_cases": "0% of any number is 0, and 100% of a number is the number itself.",
    },
    "absolute_value": {
        "name": "absolute_value",
        "symbol": "|a|",
        "arity": 1,
        "keywords": ["abs", "absolute value", "absolute"],
        "description": "Returns the non-negative distance of a number from zero.",
        "formula": "|a|",
        "example": "|-7| = 7",
        "edge_cases": "The absolute value of 0 is 0.",
    },
    "factorial": {
        "name": "factorial",
        "symbol": "!",
        "arity": 1,
        "keywords": ["factorial"],
        "description": "Multiplies all positive whole numbers from 1 up to the given integer.",
        "formula": "n!",
        "example": "5! = 120",
        "edge_cases": "Defined only for non-negative integers; 0! = 1.",
    },
}

SYMBOLS = {
    "+": "addition",
    "-": "subtraction",
    "*": "multiplication",
    "×": "multiplication",
    "/": "division",
    "÷": "division",
    "//": "floor_division",
    "%": "modulo",
    "**": "exponentiation",
    "^": "exponentiation",
    "√": "square_root",
    "∛": "cube_root",
    "!": "factorial",
}

KEYWORD_TO_OPERATION = {
    keyword: op_name
    for op_name, details in OPERATIONS.items()
    for keyword in [op_name, op_name.replace("_", " "), *details["keywords"]]
}

ORDER_OF_OPERATIONS = {
    "name": "PEMDAS / BODMAS",
    "steps": [
        "Parentheses / Brackets: ( )",
        "Exponents / Orders: powers and roots",
        "Multiplication and Division (including floor division and modulo), left to right",
        "Addition and Subtraction, left to right",
    ],
}

PROPERTIES = {
    "commutative": "Order does not change the result for addition (a + b = b + a) and multiplication (a * b = b * a).",
    "associative": "Grouping does not change the result for addition and multiplication: (a + b) + c = a + (b + c).",
    "distributive": "Multiplication distributes over addition and subtraction: a * (b + c) = a*b + a*c.",
    "identity": "Adding 0 or multiplying by 1 leaves any number unchanged.",
    "zero_property": "Multiplying any number by 0 gives 0.",
    "inverse": "a + (-a) = 0 for addition, and a * (1/a) = 1 for non-zero multiplication.",
}

ARITHMETIC_TEMPLATES = {
    "binary_result": "The result of {a} {symbol} {b} is {result}.",
    "unary_result": "The {display_name} of {a} is {result}.",
    "percentage_result": "{a}% of {b} is {result}.",
    "expression_result": "The result of {expression} is {result}.",
    "operation_info": (
        "{title} ({symbol}): {description} Formula: {formula}. "
        "Example: {example}. Note: {edge_cases}"
    ),
    "division_by_zero": "I cannot divide by zero because division by zero is undefined.",
    "negative_sqrt": "I cannot calculate the real square root of a negative number ({a}).",
    "invalid_factorial": "Factorial is only defined for non-negative whole numbers.",
    "large_factorial": "That factorial input is too large to display cleanly (maximum 100).",
    "invalid_expression": "I could not evaluate that arithmetic expression. Please check the numbers and operators.",
}


def format_number(value: int | float) -> str:
    """Format numeric results cleanly without unnecessary trailing '.0'."""
    if isinstance(value, bool):
        return str(int(value))
    if isinstance(value, int):
        return str(value)
    if math.isinf(value) or math.isnan(value):
        raise ValueError("The result is not a finite real number.")
    if value.is_integer():
        return str(int(value))
    return f"{value:.10f}".rstrip("0").rstrip(".")


def _add(a: float, b: float) -> float:
    return a + b


def _subtract(a: float, b: float) -> float:
    return a - b


def _multiply(a: float, b: float) -> float:
    return a * b


def _divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError(ARITHMETIC_TEMPLATES["division_by_zero"])
    return a / b


def _floor_divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError(ARITHMETIC_TEMPLATES["division_by_zero"])
    return a // b


def _modulo(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError(ARITHMETIC_TEMPLATES["division_by_zero"])
    return a % b


def _power(a: float, b: float) -> float:
    if abs(b) > 1000:
        raise ValueError("That exponent is too large to compute safely.")
    if a == 0 and b < 0:
        raise ZeroDivisionError(ARITHMETIC_TEMPLATES["division_by_zero"])
    result = a**b
    if isinstance(result, complex):
        raise ValueError("That power produces a complex number rather than a real number.")
    return result


def _square_root(a: float) -> float:
    if a < 0:
        raise ValueError(ARITHMETIC_TEMPLATES["negative_sqrt"].format(a=format_number(a)))
    return math.sqrt(a)


def _cube_root(a: float) -> float:
    return math.cbrt(a)


def _percentage(a: float, b: float) -> float:
    return (a / 100) * b


def _absolute_value(a: float) -> float:
    return abs(a)


def _factorial(a: float) -> int:
    if isinstance(a, float) and not a.is_integer():
        raise ValueError(ARITHMETIC_TEMPLATES["invalid_factorial"])
    n = int(a)
    if n < 0:
        raise ValueError(ARITHMETIC_TEMPLATES["invalid_factorial"])
    if n > 100:
        raise ValueError(ARITHMETIC_TEMPLATES["large_factorial"])
    return math.factorial(n)


OPERATION_FUNCTIONS = {
    "addition": _add,
    "subtraction": _subtract,
    "multiplication": _multiply,
    "division": _divide,
    "floor_division": _floor_divide,
    "modulo": _modulo,
    "exponentiation": _power,
    "square_root": _square_root,
    "cube_root": _cube_root,
    "percentage": _percentage,
    "absolute_value": _absolute_value,
    "factorial": _factorial,
}

_AST_BINARY_OPS = {
    ast.Add: _add,
    ast.Sub: _subtract,
    ast.Mult: _multiply,
    ast.Div: _divide,
    ast.FloorDiv: _floor_divide,
    ast.Mod: _modulo,
    ast.Pow: _power,
}

_AST_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def get_operation_info(operation: str) -> dict | None:
    """Look up metadata for an arithmetic operation by name, keyword, or symbol."""
    key = operation.strip().lower()
    if key in OPERATIONS:
        return OPERATIONS[key]
    if key in SYMBOLS:
        return OPERATIONS[SYMBOLS[key]]
    op_name = KEYWORD_TO_OPERATION.get(key)
    return OPERATIONS.get(op_name) if op_name else None


def perform_operation(operation: str, *operands: int | float) -> int | float:
    """Perform a named arithmetic operation on the provided operands."""
    info = get_operation_info(operation)
    if info is None:
        raise ValueError(f"Unknown arithmetic operation: '{operation}'.")

    op_name = info["name"]
    expected = info["arity"]
    if len(operands) != expected:
        raise ValueError(
            f"Operation '{op_name}' expects {expected} operand(s), got {len(operands)}."
        )

    func = OPERATION_FUNCTIONS[op_name]
    result = func(*operands)
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


def _eval_ast_node(node: ast.AST) -> int | float:
    """Safely evaluate an AST node restricted strictly to arithmetic operations."""
    if isinstance(node, ast.Expression):
        return _eval_ast_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _AST_UNARY_OPS:
        return _AST_UNARY_OPS[type(node.op)](_eval_ast_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _AST_BINARY_OPS:
        left = _eval_ast_node(node.left)
        right = _eval_ast_node(node.right)
        return _AST_BINARY_OPS[type(node.op)](left, right)
    raise ValueError(ARITHMETIC_TEMPLATES["invalid_expression"])


def evaluate_expression(expression: str) -> int | float:
    """Safely evaluate a raw arithmetic expression like '(2 + 3) * 4'."""
    cleaned = (
        expression.strip()
        .replace("×", "*")
        .replace("÷", "/")
        .replace("\u2212", "-")
        .replace("^", "**")
    )
    if not cleaned or not re.fullmatch(r"[\d\s+\-*/%().]+", cleaned):
        raise ValueError(ARITHMETIC_TEMPLATES["invalid_expression"])

    try:
        tree = ast.parse(cleaned, mode="eval")
    except SyntaxError as exc:
        raise ValueError(ARITHMETIC_TEMPLATES["invalid_expression"]) from exc

    result = _eval_ast_node(tree)
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


# Aggregate dictionary for easy inspection or bulk access from other modules
ARITHMETICS_DATA = {
    "operations": OPERATIONS,
    "symbols": SYMBOLS,
    "keyword_to_operation": KEYWORD_TO_OPERATION,
    "order_of_operations": ORDER_OF_OPERATIONS,
    "properties": PROPERTIES,
    "templates": ARITHMETIC_TEMPLATES,
}
