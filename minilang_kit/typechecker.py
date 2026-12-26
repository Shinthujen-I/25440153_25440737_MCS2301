"""Type checker for MiniLang.

Follows the attribute grammar in the report (Appendix A):
  env  - inherited attribute, maps a name to its type
  type - synthesised attribute, the value returned by type_of
Types are "int", "bool" and "int -> int" (functions).
"""
from .ast_nodes import (Node, Num, Bool, Var, BinOp, Not, Let, If, FunDef,
                        Call, Max)
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"

ARITH = {"+", "-", "*", "/", "^"}
COMPARE = {"<", "=="}
LOGIC = {"and", "or", "xor"}


def type_of(node: Node, env: dict[str, str]) -> str:
    if isinstance(node, Num):
        return INT
    if isinstance(node, Bool):
        return BOOL

    if isinstance(node, Var):
        if node.name not in env:
            raise TypeCheckError(f"undeclared variable '{node.name}'")
        if env[node.name] == FUN:
            raise TypeCheckError(f"function '{node.name}' used as a value")
        return env[node.name]

    if isinstance(node, BinOp):
        lt = type_of(node.left, env)
        rt = type_of(node.right, env)
        if node.op in ARITH or node.op in COMPARE:
            want, result = INT, (INT if node.op in ARITH else BOOL)
        elif node.op in LOGIC:
            want, result = BOOL, BOOL
        else:
            raise TypeCheckError(f"unknown operator '{node.op}'")
        if lt != want or rt != want:
            raise TypeCheckError(
                f"'{node.op}' expects {want} operands, got {lt} and {rt}")
        return result

    if isinstance(node, Not):
        t = type_of(node.expr, env)
        if t != BOOL:
            raise TypeCheckError(f"'not' expects bool, got {t}")
        return BOOL

    if isinstance(node, Let):
        t = type_of(node.value, env)
        return type_of(node.body, {**env, node.name: t})

    if isinstance(node, If):
        c = type_of(node.cond, env)
        if c != BOOL:
            raise TypeCheckError(f"if condition must be bool, got {c}")
        t1 = type_of(node.then_branch, env)
        t2 = type_of(node.else_branch, env)
        if t1 != t2:
            raise TypeCheckError(
                f"if branches have different types: {t1} and {t2}")
        return t1

    if isinstance(node, FunDef):
        # the function name is not visible in its own body (not recursive)
        bt = type_of(node.body, {**env, node.param: INT})
        if bt != INT:
            raise TypeCheckError(
                f"function '{node.name}' must return int, got {bt}")
        return type_of(node.rest, {**env, node.name: FUN})

    if isinstance(node, Call):
        if env.get(node.name) != FUN:
            raise TypeCheckError(f"'{node.name}' is not a function")
        at = type_of(node.arg, env)
        if at != INT:
            raise TypeCheckError(
                f"argument of '{node.name}' must be int, got {at}")
        return INT

    if isinstance(node, Max):
        lt = type_of(node.left, env)
        rt = type_of(node.right, env)
        if lt != INT or rt != INT:
            raise TypeCheckError(f"max expects int arguments, got {lt} and {rt}")
        return INT

    raise TypeCheckError(f"unknown expression {node!r}")


def check(node: Node) -> str:
    return type_of(node, {})
