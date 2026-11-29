m=$(printf '\001')
s=$(printf '\006')
( echo $(( '1' + 2 )) ) 2>/dev/null || echo "refused single quote"
( echo $(( 1 # 2 )) ) 2>/dev/null || echo "refused hash"
( echo $(( \$i )) ) 2>/dev/null || echo "refused escaped dollar"
( echo $(( 1 \+ 2 )) ) 2>/dev/null || echo "refused backslash plus"
( eval 'echo $(( (1+2 ))' ) 2>/dev/null || echo "refused unbalanced"
( eval "echo \$(( 1 ${m}+ 2 ))" ) 2>/dev/null || echo "refused mark byte"
( eval "echo \$(( 1 ${s}+ 2 ))" ) 2>/dev/null || echo "refused mark six"
echo done
