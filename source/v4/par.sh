# par.sh outDir scale "cells for process 1" "cells for process 2" ...   (cells joined with -)
O=$1; S=$2; shift 2; for c in "$@"; do python3 edit.py $O $S -$c- 2>&1 | grep -v "out#\|vost" & done; wait
