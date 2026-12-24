# all.sh outDir : slow-motion in-betweens, then every frame in 1080x1920 (resumes where it stopped)
python3 edit.py need > ../vid/v5/need.txt
for k in 0 1 2 3; do python3 ai.py ../vid/v5/need.txt $k 4 & done; wait
for a in $(seq 0 12 $((${N:-1395}-1))); do echo $a:$((a+12)); done | xargs -P4 -n4 python3 edit.py $1 1
echo finished
