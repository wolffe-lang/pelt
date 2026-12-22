(
    i=2
    a=([i+=1]=$i "$i" [i+=1]=$i "$i")
    declare -p a
    printf 'i=%s\n' "$i"
)
(
    a=(before)
    i=2
    a+=([i+=1]=$i)
    declare -p a
    printf 'i=%s\n' "$i"
)
(
    unset v
    i=2
    f() {
        local -a a=("${v:=first}" "$v" [i+=1]="$i" "$(printf child)")
        declare -p a
    }
    f
    printf 'v=%s i=%s\n' "$v" "$i"
)
(
    i=1
    a=([i]=$i "$((i+=4))")
    declare -p a
    printf 'i=%s\n' "$i"
)
(
    i=2
    trap 'printf "failure i=%s\n" "$i"; exit 73' EXIT
    a=([i+=1]=ok [i+=1]=${missing:?rhs-stop})
    printf 'unreached\n'
)
printf 'failure status=%s\n' "$?"
