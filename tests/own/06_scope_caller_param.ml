# Scoping program 1: the caller's parameter has the same name as a free variable
# static: double uses n = 2 from its definition, so 11 * 2
# dynamic: at the call inside apply, n = 10, so 11 * 10
# expect ast: (let n 2 (fun double x (* x n) (fun apply n (call double (+ n 1)) (call apply 10))))
# expect check: OK
# expect static: 22
# expect dynamic: 110
let n = 2 in
let fun double(x) = x * n in
let fun apply(n) = double(n + 1) in
apply(10)
