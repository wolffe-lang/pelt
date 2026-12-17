show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
check() {
    show "${a[*]+plain}" "${a[*]:+colon}"
    show ${a[*]+plain} ${a[*]:+colon}
    show ${a[*]:+"${a[@]}"}
}
unset a
check
a=('')
check
a=('' '')
check
IFS=
check
a=('' [7]=last)
check
