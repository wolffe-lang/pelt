export PELT_ARRAY=seed
printenv PELT_ARRAY
printf 'scalar=%s\n' "$?"
PELT_ARRAY[3]=three
printenv PELT_ARRAY
printf 'promoted=%s\n' "$?"
export PELT_ARRAY
printf 'export=%s\n' "$?"
declare -p PELT_ARRAY
( printf 'sub=<%s>\n' "${PELT_ARRAY[*]}" )
( exec printenv PELT_ARRAY )
printf 'exec=%s\n' "$?"
unset PELT_ARRAY
PELT_ARRAY=(zero one)
export PELT_ARRAY
printenv PELT_ARRAY
printf 'fresh=%s\n' "$?"
unset PELT_ARRAY
export PELT_ARRAY=again
printenv PELT_ARRAY
printf 'again=%s\n' "$?"
