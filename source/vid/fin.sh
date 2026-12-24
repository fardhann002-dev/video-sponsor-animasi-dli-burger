v=$1
if [ $v = 1 ]; then P='a b c d'; else P='a1 a2 b1 b2 c d'; fi; for q in $P; do echo "file 'part/$v$q.mp4'"; done > l$v.txt
J=$(ffmpeg -hide_banner -i mix$v.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y -f concat -safe 0 -i l$v.txt -i mix$v.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "volume=$(python3 -c "print(-13.4-($(g input_i)))")dB,aresample=192000,alimiter=limit=0.75:attack=2:release=60:level=false,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart out$v.mp4
ffmpeg -v error -y -i out$v.mp4 -vf "fps=1.25,scale=225:-1,tile=8x5" -frames:v 1 look/fin$v.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=size -of compact out$v.mp4
ffmpeg -hide_banner -i out$v.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
