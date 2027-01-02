# all.sh : both videos in full size, everything in the background (resumes where it stopped). needs THREE and NODE_PATH, see type.sh
V=../vid/a7; fr() { for a in $(seq 0 12 $(($1-1))); do echo $a:$((a+12)); done; }
pgrep -f type_shoot.js > /dev/null || { bash type.sh $V/typeA.json $V/typeA 1; bash type.sh $V/typeB.json $V/typeB 1; } &
bash ai.sh $V/needA.txt 4; echo A in-betweens done
until [ $(ls $V/typeA | wc -l) -ge 665 ]; do sleep 2; done
fr 1656 | xargs -P4 -n6 python3 wipe.py frames $V/fA 1; echo A frames done
bash ai.sh $V/needB.txt 4; echo B in-betweens done
until [ $(ls $V/typeB | wc -l) -ge 579 ]; do sleep 2; done
fr 1860 | xargs -P4 -n6 python3 ramp.py $V/fB 1; echo B frames done
