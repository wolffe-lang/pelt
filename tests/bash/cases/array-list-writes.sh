unset v
i=2 j=7
f() {
    local -a a=("${v:=first}" "$v" [i+=1]="$((j+=1))" "$(printf child)")
    declare -p a
}
f
printf 'v=%s i=%s j=%s\n' "$v" "$i" "$j"
