# every digit as 9, the whole seconds as one
shape() { sed -E 's/[0-9]/9/g; s/9+([.m])/9\1/g'; }
{ time :; } 2>&1 | shape
{ time -p :; } 2>&1 | shape
{ TIMEFORMAT='%R %U %S %lR %3lU %0R %1R %2S %6R %9U %0lS'; time :; } 2>&1 | shape
{ TIMEFORMAT='%%|a\tb|%P|x%'; time :; } 2>&1 | shape
{ TIMEFORMAT=$'one\n\ttwo'; time :; } 2>&1
{ TIMEFORMAT=; time :; } 2>&1
{ TIMEFORMAT=%R; time -p :; } 2>&1 | shape
echo end
