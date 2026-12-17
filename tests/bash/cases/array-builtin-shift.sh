a=(2 1)
set -- A B C D E F
shift "${a[1]}"
printf 'first=%s left=%s\n' "$1" "$#"
i=0
shift "${a[i++]}"
printf 'next=%s left=%s i=%s\n' "$1" "$#" "$i"
