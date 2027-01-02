# alljj.sh : both beat edits in full size (resumes where it stopped)
V=../vid/a8; O=${O:-g}; fr() { for a in $(seq 0 10 $(($1-1))); do echo $a:$((a+10)); done; }
fl() { for k in 0 1 2 3; do EDIT=$1 python3 jj.py flow $k 4 & done; wait; echo $1 flow done; }
n() { EDIT=$1 python3 -c "import jj; print(jj.N)"; }
for e in cutsB cutsA; do fl $e; export EDIT=$e; fr $(n $e) | xargs -P4 -n5 python3 jj.py frames $V/${O}_$e 1; echo $e frames done; done
