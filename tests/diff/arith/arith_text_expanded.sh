i=3
echo "param $(( $i + 1 )) $(( ${i} * 2 ))"
echo "cmdsub $(( $(echo 3) + 1 )) $(( `echo 2` * 2 ))"
echo "continued $(( 1 + \
2 ))"
echo "nested $(( $((i+1)) * 2 ))"
( echo $(( 1 + 2 \
)) ) 2>/dev/null || echo "refused continuation"
