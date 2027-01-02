# type.sh list.json outDir parts : renders the 3D words (needs THREE=path/to/node_modules/three, NODE_PATH for playwright)
for k in $(seq 0 $(($3-1))); do node ../v5/type_shoot.js $1 $2 $k $3 & done; wait; echo words finished
