"""Recursive-descent parser for MiniLang.

One method per nonterminal in grammar.ebnf. The left-recursive rules
(Or, Xor, And, Add, Mul, Pow) are written as while loops, which builds
the tree to the left, so these operators are left-associative.
Comparison is non-associative: at most one < or == per level.
"""
from .ast_nodes import (Node, Num, Bool, Var, BinOp, Not, Let, If, FunDef,
                        Call, Max)
from .errors import ParseError
from .lexer import Token, tokenize


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self, ahead: int = 0) -> Token:
        i = min(self.pos + ahead, len(self.tokens) - 1)
        return self.tokens[i]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    def error(self, wanted: str):
        tok = self.peek()
        raise ParseError(tok.line, tok.col, wanted)

    # ---- grammar ----

    def parse_program(self) -> Node:
        node = self.parse_expr()
        if not self.check("EOF"):
            self.error("end of input")
        return node

    # Expr = LetExpr | FunExpr | IfExpr | Or
    def parse_expr(self) -> Node:
        if self.check("KEYWORD", "let"):
            if self.peek(1).kind == "KEYWORD" and self.peek(1).value == "fun":
                return self.parse_fun()
            return self.parse_let()
        if self.check("KEYWORD", "if"):
            return self.parse_if()
        return self.parse_or()

    # LetExpr = "let" IDENT "=" Expr "in" Expr
    def parse_let(self) -> Node:
        self.expect("KEYWORD", "let")
        name = self.expect("IDENT").value
        self.expect("OP", "=")
        value = self.parse_expr()
        self.expect("KEYWORD", "in")
        body = self.parse_expr()
        return Let(name, value, body)

    # FunExpr = "let" "fun" IDENT "(" IDENT ")" "=" Expr "in" Expr
    def parse_fun(self) -> Node:
        self.expect("KEYWORD", "let")
        self.expect("KEYWORD", "fun")
        name = self.expect("IDENT").value
        self.expect("OP", "(")
        param = self.expect("IDENT").value
        self.expect("OP", ")")
        self.expect("OP", "=")
        body = self.parse_expr()
        self.expect("KEYWORD", "in")
        rest = self.parse_expr()
        return FunDef(name, param, body, rest)

    # IfExpr = "if" Expr "then" Expr "else" Expr
    def parse_if(self) -> Node:
        self.expect("KEYWORD", "if")
        cond = self.parse_expr()
        self.expect("KEYWORD", "then")
        then_branch = self.parse_expr()
        self.expect("KEYWORD", "else")
        else_branch = self.parse_expr()
        return If(cond, then_branch, else_branch)

    # Or = Or "or" Xor | Xor
    def parse_or(self) -> Node:
        left = self.parse_xor()
        while self.match("KEYWORD", "or"):
            left = BinOp("or", left, self.parse_xor())
        return left

    # Xor = Xor "xor" And | And
    def parse_xor(self) -> Node:
        left = self.parse_and()
        while self.match("KEYWORD", "xor"):
            left = BinOp("xor", left, self.parse_and())
        return left

    # And = And "and" Not | Not
    def parse_and(self) -> Node:
        left = self.parse_not()
        while self.match("KEYWORD", "and"):
            left = BinOp("and", left, self.parse_not())
        return left

    # Not = "not" Not | Cmp
    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_cmp()

    # Cmp = Add ("<" | "==") Add | Add
    def parse_cmp(self) -> Node:
        left = self.parse_add()
        if self.check("OP", "<") or self.check("OP", "=="):
            op = self.advance().value
            return BinOp(op, left, self.parse_add())
        return left

    # Add = Add ("+" | "-") Mul | Mul
    def parse_add(self) -> Node:
        left = self.parse_mul()
        while self.check("OP", "+") or self.check("OP", "-"):
            op = self.advance().value
            left = BinOp(op, left, self.parse_mul())
        return left

    # Mul = Mul ("*" | "/") Pow | Pow
    def parse_mul(self) -> Node:
        left = self.parse_pow()
        while self.check("OP", "*") or self.check("OP", "/"):
            op = self.advance().value
            left = BinOp(op, left, self.parse_pow())
        return left

    # Pow = Pow "^" Atom | Atom      (left-associative, d1 = 3 is odd)
    def parse_pow(self) -> Node:
        left = self.parse_atom()
        while self.match("OP", "^"):
            left = BinOp("^", left, self.parse_atom())
        return left

    # Atom = INT | "true" | "false" | IDENT | IDENT "(" Expr ")"
    #      | "max" "(" Expr "," Expr ")" | "(" Expr ")"
    def parse_atom(self) -> Node:
        tok = self.peek()
        if tok.kind == "INT":
            self.advance()
            return Num(int(tok.value))
        if self.match("KEYWORD", "true"):
            return Bool(True)
        if self.match("KEYWORD", "false"):
            return Bool(False)
        if self.match("KEYWORD", "max"):
            self.expect("OP", "(")
            left = self.parse_expr()
            self.expect("OP", ",")
            right = self.parse_expr()
            self.expect("OP", ")")
            return Max(left, right)
        if tok.kind == "IDENT":
            self.advance()
            if self.match("OP", "("):
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(tok.value, arg)
            return Var(tok.value)
        if self.match("OP", "("):
            inner = self.parse_expr()
            self.expect("OP", ")")
            return inner
        self.error("expression")


def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
