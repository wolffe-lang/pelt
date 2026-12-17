show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
a=([3]='two words' '' [9]='f?')
show ${a[@]+"${a[@]}"}
b=(first)
b+=(${a[@]+"${a[@]}"} last)
show "${b[@]}"
result=$(show ${a[@]+"${a[@]}"})
printf 'sub=%s\n' "$result"
