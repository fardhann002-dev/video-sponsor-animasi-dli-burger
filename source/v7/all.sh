# all.sh : both videos in full size, everything in the background (resumes where it stopped). needs THREE and NODE_PATH, see type.sh
V=../vid/a7; export TYPE=$V/typeA2 TYPEB=$V/typeB2; fr() { for a in $(seq 0 12 $(($1-1))); do echo $a:$((a+12)); done; }
bash type.sh $V/typeA.json $TYPE 2 & bash type.sh $V/typeB.json $TYPEB 2 & wait; echo words done
bash ai.sh $V/needA.txt 4; echo A in-betweens done
fr 1656 | xargs -P4 -n6 python3 wipe.py frames $V/fA2 1; echo A frames done
bash ai.sh $V/needB.txt 4; echo B in-betweens done
fr 1833 | xargs -P4 -n6 python3 ramp.py $V/fB2 1; echo B frames done
