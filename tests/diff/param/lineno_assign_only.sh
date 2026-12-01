# A command made only of assignments whose word runs onto a later line:
# dash and bash --posix give the later line as LINENO.
x="$(echo
)$LINENO"; echo "a $x"
