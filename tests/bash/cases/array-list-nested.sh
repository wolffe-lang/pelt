set -u
a=([7]=global)
inner() {
    declare -a a=("${a[@]}" inner)
    a+=(more [8]=last)
    declare -p a
}
outer() {
    local a=(private 'two words' '')
    inner
    declare -p a
}
outer
declare -p a
