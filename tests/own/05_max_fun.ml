# max inside a function, and division rounding toward zero
# expect ast: (fun clamp n (max n 0) (+ (+ (call clamp (- 0 7)) (call clamp 5)) (/ (- 0 7) 2)))
# expect check: OK
# expect static: 2
# expect dynamic: 2
let fun clamp(n) = max(n, 0) in
clamp(0 - 7) + clamp(5) + (0 - 7) / 2
