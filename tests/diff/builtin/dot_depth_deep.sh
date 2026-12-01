# The shell under test (../sh) runs a file that sources itself with .
# 3000 levels deep. /bin/sh's ulimit fixes its stack at 8 MiB before the
# exec, so that a host's default stack cannot move the depth.
cat > d.sh <<'EOT'
if [ "$k" -gt 0 ]; then k=$((k - 1)); . ./d.sh; else echo bottom; fi
EOT
cat > deep.sh <<'EOT'
k=3000; . ./d.sh
echo after
EOT
/bin/sh -c 'ulimit -s 8192 && exec ../sh deep.sh'
echo "status $?"
