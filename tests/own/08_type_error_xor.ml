# Type error: xor needs bool operands
# expect ast: (xor (+ 1 2) true)
# expect check: TYPE ERROR
1 + 2 xor true
