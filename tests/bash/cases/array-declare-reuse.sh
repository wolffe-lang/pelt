a=([3]='two words' '$x"\' [8]='line
break')
saved=$(declare -p a)
printf '%s\n' "$saved"
unset a
eval "$saved"
printf 'restore=%s keys=<%s>\n' "$?" "${!a[*]}"
printf '<%s>\n' "${a[@]}"
