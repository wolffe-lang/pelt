readonly r=1
f() { echo "in f"; }
a=0
unset b
(trap 'echo "cat: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 cat </dev/null; echo "not reached")
(trap 'echo "path: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 /bin/cat </dev/null; echo "not reached")
(trap 'echo "missing: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 nosuchcmd_x; echo "not reached")
(trap 'echo "repeat: a=$a b=${b-unset}"' EXIT; a=1 a=2 b=1 r=2 cat </dev/null; echo "not reached")
(trap 'echo "function: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 f; echo "not reached")
(trap 'echo "builtin: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 true; echo "not reached")
(trap 'echo "read: a=$a b=${b-unset}"' EXIT; a=1 b=1 r=2 read x </dev/null; echo "not reached")
echo "after: a=$a b=${b-unset}"
