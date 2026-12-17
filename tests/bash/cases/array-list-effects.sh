unset v
i=2
f() {
    local -a a=("${v:=first}" "$v" [i+=1]="$i" "$(printf child)")
    declare -p a
}
f
printf 'v=%s i=%s\n' "$v" "$i"
