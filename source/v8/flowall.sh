#!/bin/bash
# in-between motion for one edit: flowall.sh edit
cd "$(dirname "$0")"; for k in 0 1 2; do EDIT=$1 python3 recap.py flow $k 3 & done; wait
