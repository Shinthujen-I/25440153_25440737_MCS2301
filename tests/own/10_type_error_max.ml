# Type error: max takes two ints
# expect ast: (max 3 (< 2 1))
# expect check: TYPE ERROR
max(3, 2 < 1)
