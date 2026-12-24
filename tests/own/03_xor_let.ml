# xor is left-associative and works with let and if
# expect ast: (let a (< 3 5) (let b (not (== 2 2)) (if (xor (xor a b) false) 1 0)))
# expect check: OK
# expect static: 1
# expect dynamic: 1
let a = 3 < 5 in
let b = not (2 == 2) in
if a xor b xor false then 1 else 0
