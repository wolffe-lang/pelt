stamp=${EPOCHREALTIME:-}
whole=${stamp%.*}
fraction=${stamp#*.}
case $stamp in
    *.??????)
        case $whole in ''|*[!0-9]*) printf 'timestamp=invalid\n'; exit;; esac
        case $fraction in
            *[!0-9]*) printf 'timestamp=invalid\n';;
            *) printf 'timestamp=decimal-with-microseconds\n';;
        esac;;
    *) printf 'timestamp=invalid\n';;
esac
