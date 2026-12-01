# Inside a function dash numbers lines from the function's first line;
# bash --posix and pelt number the script's lines (param/c_lineno). A bare
# LINENO in arithmetic gives the same line as $LINENO.
f() {
  echo "a $LINENO $((LINENO))"
}
f
g() { echo "b $LINENO $((LINENO))"; }
g
