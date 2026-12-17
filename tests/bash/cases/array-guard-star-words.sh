show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
a=([3]='two words' '' [9]='f?')
IFS=:
show ${a[*]+"${a[*]}"}
show ${a[*]+"${a[@]}"}
show pre${a[*]+"${a[@]}"}post
IFS=
show ${a[*]+"${a[*]}"}
show ${a[*]+"${a[@]}"}
