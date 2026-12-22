# Run-time error: division by zero
# expect ast: (/ 10 (- 5 5))
# expect check: OK
# expect static: RUNTIME ERROR
# expect dynamic: RUNTIME ERROR
10 / (5 - 5)
