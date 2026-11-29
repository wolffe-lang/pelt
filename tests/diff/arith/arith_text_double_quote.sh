# the two shells differ; pelt follows dash
( echo $(( "1" + 2 )) ) 2>/dev/null || echo "refused double quote"
echo done
