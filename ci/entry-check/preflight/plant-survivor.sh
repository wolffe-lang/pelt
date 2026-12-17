# The batch preflight: a process that outlives the run.
sleep 30 </dev/null >/dev/null 2>&1 &
printf 'preflight ok\n'
printf 'bytes\n' > /out/x
