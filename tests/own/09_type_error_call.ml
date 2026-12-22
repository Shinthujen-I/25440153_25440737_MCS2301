# Type error: boolean argument to a function
# expect ast: (fun inc x (+ x 1) (call inc true))
# expect check: TYPE ERROR
let fun inc(x) = x + 1 in
inc(true)
