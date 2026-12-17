set -uo pipefail
now=1000
deadline=1300
[[ "$now" =~ ^[0-9]+$ && "$deadline" =~ ^[0-9]+$ ]] || exit 2
remaining=$((10#$deadline - 10#$now))
printf '%s %s %s\n' "$((remaining - 30))" "$((remaining - 60))" "$((remaining - 90))"
