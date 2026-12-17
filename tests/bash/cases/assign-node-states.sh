show() { printf '%s:' "${#a[@]}"; printf ' <%s>' "${a[@]}"; printf '\n'; }
plain() { a=v; }
element() { a[2]=w; }
for state in scalar indexed readonly; do
    case $state in
        scalar) a=s ;;
        indexed) a=(x y z) ;;
        readonly) readonly a ;;
    esac
    for form in loop function eval; do
        (
            case $form in
                loop) for k in 1 2; do a=v; done ;;
                function) plain ;;
                eval) eval 'a=v' ;;
            esac && show
        )
        printf '%s %s plain status=%s\n' "$state" "$form" "$?"
        (
            case $form in
                loop) for k in 1 2; do a[2]=w; done ;;
                function) element ;;
                eval) eval 'a[2]=w' ;;
            esac && show
        )
        printf '%s %s element status=%s\n' "$state" "$form" "$?"
    done
done
show
