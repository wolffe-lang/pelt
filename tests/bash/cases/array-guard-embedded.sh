show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
a=('one two' '' last)
show before pre${a[@]+"${a[@]}"}post after
show "pre${a[@]:-fallback}post"
show ${a[@]+"${a[@]}"}${a[@]+"${a[@]}"}
a=()
show "${a[@]+alternate}"
show "pre${a[*]+alternate}post"
show ${a[@]+alternate} tail
