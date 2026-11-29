# pin: dash refuses i++ and i-- and reads a--b as 9, as pelt does; bash --posix increments and refuses a--b
i=5; (x=$((i++)); echo "i++ taken $x $i") 2>/dev/null || echo "i++ refused"
i=5; (x=$((i--)); echo "i-- taken $x $i") 2>/dev/null || echo "i-- refused"
a=7; b=2; (x=$((a--b)); echo "a--b $x") 2>/dev/null || echo "a--b refused"
echo "after $i $a"
