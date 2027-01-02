#!/bin/bash
# one recap edit from motion to finished frames: make.sh cuts7|cuts8   (sound: soundrec.py, then ../v7/finish.sh and ../v7/mute.sh)
cd "$(dirname "$0")"; export EDIT=$1; O=../vid/a8/h_$1; mkdir -p $O; N=$(python3 recap.py info | awk '{print $2; exit}')
for k in 0 1 2 3; do python3 recap.py flow $k 4 & done; wait; for k in 0 1 2 3; do python3 recap.py frames $O 1 $k:$N:4 & done; wait; ls $O | wc -l
