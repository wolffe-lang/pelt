# The shell under test (../sh) runs a function that calls itself through eval
# 10 levels deep. /bin/sh's ulimit fixes its stack at 8 MiB before the
# exec, so that a host's default stack cannot move the depth. Where
# /bin/sh is pelt (PAX) the row cannot run: pelt has no ulimit yet.
cat > deep.sh <<'EOT'
f() { if [ "$1" -gt 0 ]; then eval "f $(($1 - 1))"; else echo bottom; fi; }
f 10
echo after
EOT
/bin/sh -c 'ulimit -s 8192 && exec ../sh deep.sh'
echo "status $?"
