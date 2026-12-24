# name file start dur
cut(){ ffmpeg -v error -y -ss $3 -t $4 -i "dl/$2" -map 0:v:0 -map 0:a:0 -vf "fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p" -c:v libx264 -preset veryfast -crf 12 -c:a pcm_s16le -ar 48000 -ac 2 "clips/$1.mov"; }
A=IMG_4117.mov; B=20261105_121931.mp4
(cut a1 $A 100.9 1.6; cut a2 $A 103.3 1.6; cut b $A 28.4 2.8; cut c $A 32.6 4.0) &
(cut d $A 42.0 1.6; cut e $A 74.7 5.2; cut f1 $A 96.9 2.8; cut f2 $A 104.9 2.8) &
(cut g $A 107.5 5.2; cut h $A 63.5 5.2; cut p1 $B 0.1 2.4; cut p4 $B 3.5 1.4) &
(cut p5 $B 15.4 1.4; cut p6 $B 31.5 1.4; cut p7 $B 41.4 1.4; cut p2 IMG_6205.MOV 1.6 3.6; cut p3 IMG_6202.MOV 0.2 5.0) &
wait
