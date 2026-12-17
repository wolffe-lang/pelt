show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
check() {
    show ${a[@]+"${a[@]}"} end
    for value in ${a[@]+"${a[@]}"}; do printf 'unexpected\n'; done
    args=(begin ${a[@]+"${a[@]}"} end)
    show "${args[@]}"
}
unset a
check
declare -a a
check
a=()
check
a[4]=one
unset 'a[4]'
check
