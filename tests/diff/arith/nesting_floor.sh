# The shell under test (../sh) evaluates arithmetic nested 1000 levels
# deep in parentheses, and 1000 levels deep in ?:'s third operand.
# /bin/sh's ulimit fixes its stack at 8 MiB before the exec, so that a
# host's default stack cannot move the depth. Where /bin/sh is pelt
# (PAX) the row cannot run: pelt has no ulimit yet.
cat > deep.sh <<'EOT'
e=1; i=0; while [ $i -lt 1000 ]; do e="($e)"; i=$((i + 1)); done; echo "a $(($e))"
e=1; i=0; while [ $i -lt 1000 ]; do e="0 ? 0 : $e"; i=$((i + 1)); done; echo "b $(($e))"
echo after
EOT
/bin/sh -c 'ulimit -s 8192 && exec ../sh deep.sh'
echo "status $?"
