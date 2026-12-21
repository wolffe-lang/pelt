builtin
printf 'empty=%s\n' "$?"
builtin --
printf 'delimiter=%s\n' "$?"
builtin -x
printf 'invalid-option=%s\n' "$?"
builtin -- -x
printf 'invalid-name=%s\n' "$?"
only_function() { :; }
builtin only_function
printf 'function-only=%s\n' "$?"
builtin /bin/cat
printf 'file-only=%s\n' "$?"
builtin 'if'
printf 'keyword-only=%s\n' "$?"
builtin pelt_builtin_missing
