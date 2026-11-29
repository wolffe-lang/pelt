readonly r=1
f() { echo "in f"; }
a=0
unset b
x=$(trap 'echo "cat: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 cat </dev/null; echo "not reached")
echo "[$x]"
x=$(trap 'echo "function: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 f; echo "not reached")
echo "[$x]"
echo "after: a=$a b=${b-unset}"
