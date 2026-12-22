# Run-time error: negative exponent
# expect ast: (let k (- 0 1) (^ 2 k))
# expect check: OK
# expect static: RUNTIME ERROR
# expect dynamic: RUNTIME ERROR
let k = 0 - 1 in 2 ^ k
