f() { printf '<%s>' f{1,2}; printf '\n'; }
f; f
for w in a{b,c} d; do printf '[%s]' "$w"; done; printf '\n'
for i in 1 2 3; do printf '<%s>' "$i"{a,b}; done; printf '\n'
eval 'printf "<%s>" e{1,2}'; printf '\n'
x='{p,q}'
printf '<%s>' $x "$x" y$x; printf '\n'
eval "printf '<%s>' $x"; printf '\n'
v=val
printf '<%s>' ${v} h{1,2} "${v}"{3,4} '{r,s}' \{t,u\}; printf '\n'
for round in 1 2; do
    eval 'g() { printf "<%s>" s{1,2}; }'; g; printf '\n'
    eval 'g() { printf "<%s>" plain; }'; g; printf '\n'
    printf '<%s>' t{1,2} plain2; printf '\n'
done
