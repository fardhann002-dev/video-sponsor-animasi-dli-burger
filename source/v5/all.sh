# all.sh outDir : 3D words, slow-motion in-betweens, then every frame in 1080x1920 (resumes where it stopped)
N=$(python3 edit.py info | awk 'NR==1{print $2}'); bash type.sh
python3 edit.py need > ../vid/v6/need.txt
for k in 0 1 2 3; do python3 ai.py ../vid/v6/need.txt $k 4 & done; wait
for a in $(seq 0 12 $((N-1))); do echo $a:$((a+12)); done | xargs -P4 -n4 python3 edit.py $1 1
echo finished
