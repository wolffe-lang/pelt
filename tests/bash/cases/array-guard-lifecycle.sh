show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
check() { show ${a[@]+present} "${a[*]-missing}"; }
unset a
check
declare -a a
check
a=()
check
a[7]=''
check
a[7]=x
check
unset 'a[7]'
check
unset a
a=scalar
check
a=''
check
