# MiniLang - MCS2301

| Member | Index number | GitHub |
| --- | --- | --- |
| Shinthujen Inpagaran | 25440153 | Shinthujen-I |
| Amashi Abeywickrama | 25440737 | Mashi-Abeywickrama |

Variant: d1 = 3, d2 = 7

- `^` is left-associative (d1 = 3 is odd), so `2 ^ 3 ^ 2` = 64
- Construct A (d1 = 3): `e1 xor e2`, between `or` and `and`, left-associative, bool x bool -> bool
- Construct B (d2 = 7): built-in `max(e1, e2)`, int x int -> int

Video (YouTube, unlisted): https://youtu.be/G5AHXdO_G7I

## Requirements

Python 3.10 or later, standard library only. Nothing to build or install.
On systems where `python` is not available, use `python3` in the commands below.

## Commands

    python minilang.py ast FILE                   # AST as one S-expression
    python minilang.py check FILE                 # OK or TYPE ERROR: ...
    python minilang.py run FILE --scope=static    # result under static scoping
    python minilang.py run FILE --scope=dynamic   # result under dynamic scoping

## Running the tests

Run every test in `tests/` (own and public) and write `results.txt`:

    python run_tests.py

Run only one folder:

    python run_tests.py tests/public
    python run_tests.py tests/own

Run a single test by hand, for example the first scoping program:

    python minilang.py ast tests/own/06_scope_caller_param.ml
    python minilang.py check tests/own/06_scope_caller_param.ml
    python minilang.py run tests/own/06_scope_caller_param.ml --scope=static
    python minilang.py run tests/own/06_scope_caller_param.ml --scope=dynamic

## Files

| Path | Contents |
| --- | --- |
| `minilang.py` | command-line entry point |
| `minilang_kit/lexer.py` | lexer (adds `xor` and `max` as keywords) |
| `minilang_kit/parser.py` | recursive-descent parser |
| `minilang_kit/ast_nodes.py` | AST node classes and S-expression output |
| `minilang_kit/typechecker.py` | type checker (attribute grammar) |
| `minilang_kit/interpreter.py` | interpreter with static and dynamic scoping |
| `grammar.ebnf` | grammar (Task 1) |
| `parse_tree.txt` | parse trees of the three test sentences |
| `variant.txt` | d1 and d2 |
| `tests/public/` | the five public tests from the LMS |
| `tests/own/` | our 15 test programs |
| `results.txt` | output of `python run_tests.py` |

## Test Cases

| File | Kind |
| --- | --- |
| 01_pow_left | test sentence 1, left-associative `^` |
| 02_xor_sentence | test sentence 2, `xor` |
| 03_xor_let | `xor` with `let` and `if` |
| 04_max_sentence | test sentence 3, `max` |
| 05_max_fun | `max` in a function, division toward zero |
| 06_scope_caller_param | scoping program 1 (static 22, dynamic 110) |
| 07_scope_shadow_if | scoping program 2 (static 25, dynamic 10) |
| 08, 09, 10 | type errors |
| 11, 12, 13 | parse errors |
| 14, 15 | run-time errors (division by zero, negative exponent) |
