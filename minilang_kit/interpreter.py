"""Interpreter for MiniLang (big-step semantics, Appendix B of the report).

scope is 'static' or 'dynamic'.
  static:  a function value keeps the environment where it was defined
  dynamic: the body runs in the environment at the call
Environments are dicts that are copied when extended, never changed in place.
"""
from dataclasses import dataclass

from .ast_nodes import (Node, Num, Bool, Var, BinOp, Not, Let, If, FunDef,
                        Call, Max)
from .errors import RuntimeErrorML


@dataclass
class Closure:
    name: str
    param: str
    body: Node
    env: dict


def int_div(a: int, b: int) -> int:
    # round toward zero, Python's // rounds down
    if b == 0:
        raise RuntimeErrorML("division by zero")
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def power(a: int, b: int) -> int:
    if b < 0:
        raise RuntimeErrorML(f"negative exponent in {a} ^ {b}")
    return a ** b


def need_int(v, op):
    if isinstance(v, bool) or not isinstance(v, int):
        raise RuntimeErrorML(f"'{op}' expects int, got {format_value(v)}")
    return v


def need_bool(v, op):
    if not isinstance(v, bool):
        raise RuntimeErrorML(f"'{op}' expects bool, got {format_value(v)}")
    return v


def evaluate(node: Node, env: dict, scope: str):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Bool):
        return node.value

    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(f"unbound variable '{node.name}'")
        return env[node.name]

    if isinstance(node, BinOp):
        op = node.op
        # and / or stop early, like most languages
        if op == "and":
            if not need_bool(evaluate(node.left, env, scope), op):
                return False
            return need_bool(evaluate(node.right, env, scope), op)
        if op == "or":
            if need_bool(evaluate(node.left, env, scope), op):
                return True
            return need_bool(evaluate(node.right, env, scope), op)
        a = evaluate(node.left, env, scope)
        b = evaluate(node.right, env, scope)
        if op == "xor":
            return need_bool(a, op) != need_bool(b, op)
        a, b = need_int(a, op), need_int(b, op)
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return int_div(a, b)
        if op == "^":
            return power(a, b)
        if op == "<":
            return a < b
        if op == "==":
            return a == b
        raise RuntimeErrorML(f"unknown operator '{op}'")

    if isinstance(node, Not):
        return not need_bool(evaluate(node.expr, env, scope), "not")

    if isinstance(node, Let):
        v = evaluate(node.value, env, scope)
        return evaluate(node.body, {**env, node.name: v}, scope)

    if isinstance(node, If):
        if need_bool(evaluate(node.cond, env, scope), "if"):
            return evaluate(node.then_branch, env, scope)
        return evaluate(node.else_branch, env, scope)

    if isinstance(node, FunDef):
        f = Closure(node.name, node.param, node.body, env)
        return evaluate(node.rest, {**env, node.name: f}, scope)

    if isinstance(node, Call):
        f = env.get(node.name)
        if not isinstance(f, Closure):
            raise RuntimeErrorML(f"'{node.name}' is not a function")
        arg = evaluate(node.arg, env, scope)
        base = f.env if scope == "static" else env
        return evaluate(f.body, {**base, f.param: arg}, scope)

    if isinstance(node, Max):
        a = need_int(evaluate(node.left, env, scope), "max")
        b = need_int(evaluate(node.right, env, scope), "max")
        return a if a >= b else b

    raise RuntimeErrorML(f"cannot evaluate {node!r}")


def format_value(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, Closure):
        return f"<fun {value.name}>"
    return str(value)
