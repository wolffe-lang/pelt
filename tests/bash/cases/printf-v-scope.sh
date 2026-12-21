a=([0]=zero [4]=last)
i=1
printf -v 'a[i++]' '%02d' 7
printf -v 'a[-1]' '%s' tail
printf -v a '%s' head
printf 'array=<%s,%s,%s> next=%s\n' "${a[0]}" "${a[1]}" "${a[4]}" "$i"
x=global
inner() { printf -v x '%s' nested; }
outer() {
    local x
    inner
    (printf -v x '%s' child; printf 'sub=%s\n' "$x")
    printf 'local=%s\n' "$x"
}
outer
printf 'outer=%s\n' "$x"
