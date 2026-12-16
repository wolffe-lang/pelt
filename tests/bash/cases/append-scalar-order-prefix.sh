show() {
    printf 'inside=<%s,%s>\n' "$value" "$copy"
}
value=a
value+=b value+=c copy=$value
printf 'ordered=<%s,%s>\n' "$value" "$copy"
value+=' temporary' show
printf 'outside=<%s,%s>\n' "$value" "$copy"
