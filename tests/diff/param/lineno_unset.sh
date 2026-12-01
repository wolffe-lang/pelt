# After unset LINENO, dash and bash --posix treat it as an ordinary unset
# variable (XCU 2.5.3: it may lose its special meaning).
unset LINENO
echo "a [$LINENO] $((LINENO))"
