#!/bin/sh
# одна проверка для all.sh: $1 — строка «имя<TAB>ожидание<TAB>команда», $2 — папка результатов
name=$(printf '%s' "$1"|cut -f1); exp=$(printf '%s' "$1"|cut -f2); cmd=$(printf '%s' "$1"|cut -f3-)
o=$(sh -c "$cmd" 2>&1)
if printf '%s' "$o" | grep -Eq "$exp"; then echo ok > "$2/$name"; else { echo "--- $name ---"; printf '%s\n' "$o" | tail -6; } > "$2/$name.fail"; fi
