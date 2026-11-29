x=$((1+1)) sh -c 'echo "prefix to a program: $x"'
echo "after the program: ${x-unset}"
export z=$((3*3)); sh -c 'echo "export: $z"'
readonly r=$((4+4)); echo "readonly: $r"
g() { local l=$((5+5)); echo "local: $l"; }; g
f() { y=$((6+6)); echo "in a function: $y"; }; f
echo "after the function: $y"
