show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
i=0
unset a
show ${a[@]+$absent} ${a[*]:+$((i+=10))} "${a[@]:-$((i+=1))}"
printf 'i=%s\n' "$i"
a=(ok)
show "${a[*]-$absent}" "${a[@]:+$((i+=1))}" "${a[@]:-$(printf unused)}"
show ${a[@]+"$(printf 'two words')"}
printf 'i=%s\n' "$i"
