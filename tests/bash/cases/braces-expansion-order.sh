value='x,y'
choice={red,blue}
printf 'assignment=<%s>\n' "$choice"
printf 'parameter=<%s>\n' {$value} {"$value",z}
printf 'tilde=<%s>\n' {~,literal}
