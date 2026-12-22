# Scoping program 2: limit is shadowed after capped is defined
# static: capped sees limit = 50, so capped(20) = 20, plus 5
# dynamic: capped sees limit = 5, so capped(20) = 5, plus 5
# expect ast: (let limit 50 (fun capped v (if (< v limit) v limit) (let limit 5 (+ (call capped 20) limit))))
# expect check: OK
# expect static: 25
# expect dynamic: 10
let limit = 50 in
let fun capped(v) = if v < limit then v else limit in
let limit = 5 in
capped(20) + limit
