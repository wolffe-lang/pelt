# the two shells differ; pelt follows dash
readonly r=1
f() { :; }
(r=2 cat > made.cat </dev/null)
(r=2 f > made.f)
(r=2 cat 2>err.cat </dev/null)
(r=2 f 2>err.f)
(r=2 read z 2>err.read </dev/null)
(r=2 cat > /nonexistent/f </dev/null; echo "after $?")
ls
for e in err.cat err.f err.read; do
    if [ -s "$e" ]; then echo "message in $e"; fi
done
