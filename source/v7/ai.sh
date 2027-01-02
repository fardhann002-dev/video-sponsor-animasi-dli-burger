# ai.sh list parts : slow-motion in-betweens in parallel (resumes where it stopped)
for k in $(seq 0 $(($2-1))); do python3 ai.py $1 $k $2 & done; wait; echo finished $1
