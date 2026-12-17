a=(x y)
eval 'printf "<%s>\n" "${a[]}"
printf "eval-second-line\n"'; printf 'after-eval-same-line status=%s\n' "$?"
printf 'next-line status=%s\n' "$?"
