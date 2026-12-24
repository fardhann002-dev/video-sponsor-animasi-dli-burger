# nomusic.sh 1|2 in.mp4 out.mp4 : same picture, sound = footage audio + light effects, no music. Run inside source/vid.
v=$1
python3 ../tools/music.py $v m${v}n.wav --no-music && python3 ../tools/amb.py $v --no-music
I=$(ffmpeg -hide_banner -i mix${v}n.wav -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
ffmpeg -v error -y -i "$2" -i mix${v}n.wav -map 0:v -map 1:a -c:v copy -af "volume=$(python3 -c "print(-17-($I))")dB,aresample=192000,alimiter=limit=0.72:attack=2:release=80:level=false,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
echo "$3 mix_in=$I $(ffmpeg -hide_banner -i "$3" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tr -s ' ' | tr '\n' ' ')"
