# all.sh outDir scale : every cell, 4 at a time (longest first)
printf '%s\n' 34 2 17 20 33 13 15 19 22 30 32 3 5 10 26 28 $(seq 0 34) | awk '!s[$0]++' | xargs -P4 -I{} sh -c "python3 edit.py $1 $2 -{}- 2>&1 | grep -v 'out#\|vost'"
