# prev.sh outDir scale [from to] : renders in small chunks, 4 at a time
A=${3:-0}; B=${4:-1395}; for a in $(seq $A 15 $((B-1))); do echo $a:$((a+15<B?a+15:B)); done | xargs -P4 -n3 python3 edit.py $1 $2 2>&1 | tail -5
