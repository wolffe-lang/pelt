readonly r=1
echo hi | r=2 cat || echo "refused last stage"
r=2 cat </dev/null & wait $! || echo "refused async"
x=$(r=2 cat </dev/null; echo in)
echo "x=$x"
echo done
