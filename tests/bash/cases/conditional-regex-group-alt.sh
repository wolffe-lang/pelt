[[ ( zebracat =~ (ra|ca)t && yes == yes ) || no == yes ]]; found=$?
[[ yellow =~ red|blue || yes == yes ]]; fallback=$?
[[ cat =~ ^(cat|car)$ && no == yes ]]; chain=$?
printf 'found=%s fallback=%s chain=%s\n' "$found" "$fallback" "$chain"
