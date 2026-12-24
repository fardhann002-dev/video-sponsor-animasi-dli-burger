# type.sh : renders the 3D words of every frame that has them (needs THREE=path/to/node_modules/three)
O=../vid/v6; mkdir -p $O; python3 edit.py type $O/type.json; for k in 0 1 2 3; do node type_shoot.js $O/type.json $O/type $k 4 & done; wait
