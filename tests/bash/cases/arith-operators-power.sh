printf 'right=<%s> times=<%s> unary=<%s>\n' \
    "$((2 ** 3 ** 2))" "$((2 * 3 ** 2 + 1))" "$(( -2 ** 2 ))"
