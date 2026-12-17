export PELT_ARRAY=seed
/usr/bin/printenv PELT_ARRAY
printf 'scalar=%s\n' "$?"
PELT_ARRAY[3]=three
/usr/bin/printenv PELT_ARRAY
printf 'promoted=%s\n' "$?"
export PELT_ARRAY
printf 'export=%s\n' "$?"
declare -p PELT_ARRAY
( printf 'sub=<%s>\n' "${PELT_ARRAY[*]}" )
( exec /usr/bin/printenv PELT_ARRAY )
printf 'exec=%s\n' "$?"
unset PELT_ARRAY
PELT_ARRAY=(zero one)
export PELT_ARRAY
/usr/bin/printenv PELT_ARRAY
printf 'fresh=%s\n' "$?"
unset PELT_ARRAY
export PELT_ARRAY=again
/usr/bin/printenv PELT_ARRAY
printf 'again=%s\n' "$?"
