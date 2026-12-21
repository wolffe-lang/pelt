printf() { command printf 'shadow:%s\n' "$1"; }
inner() { builtin printf 'builtin:%s\n' "$1"; }
outer() {
    local x
    builtin printf -v x '%s' assignment
    (inner sub; printf sub)
    inner "$x"
    builtin return 7
    command printf 'not reached\n'
}
outer
command printf 'outer-status=%s\n' "$?"
builtin -- builtin -- printf 'nested-wrapper\n'
builtin 'false'
command printf 'false-status=%s\n' "$?"
builtin printf '%s\n' redirected > placed
/bin/cat placed
unset -f printf
builtin printf 'after-unset\n'
