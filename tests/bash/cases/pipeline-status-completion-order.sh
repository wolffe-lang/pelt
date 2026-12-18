python3 -I -B ./pipeline-order.py first | python3 -I -B ./pipeline-order.py last
printf 'code=%s ordered=<%s>\n' "$?" "${PIPESTATUS[*]}"
