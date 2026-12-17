v='one two'
f() {
    local a=($v '' [8]=$v [5]='five' [5]='again') b=("${a[@]}" [9]=last)
    declare -p a b
}
f
