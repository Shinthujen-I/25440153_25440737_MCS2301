# Test sentence 1: ^ is left-associative (d1 = 3)
# expect ast: (- (- (^ (^ 2 3) 2) 4) (* 1 3))
# expect check: OK
# expect static: 57
# expect dynamic: 57
2 ^ 3 ^ 2 - 4 - 1 * 3
