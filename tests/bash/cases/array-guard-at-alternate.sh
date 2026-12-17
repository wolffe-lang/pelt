show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
check() {
    show "${a[@]+plain}" "${a[@]:+colon}"
    show ${a[@]+plain} ${a[@]:+colon}
}
unset a
check
a=()
check
a=('')
check
a=('' '')
check
a=('' [9]=last)
check
