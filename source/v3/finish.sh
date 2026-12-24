# finish.sh out.mp4 : frames + sound -> H.264 for Reels/TikTok (after ramp.py, shoot.js and sound.py). Run inside source/v3.
O=../vid/v3; python3 sound.py $O/mix.wav > /dev/null
I=$(ffmpeg -hide_banner -i $O/mix.wav -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
ffmpeg -v error -y -framerate 30 -i $O/out/%05d.jpg -i $O/mix.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 18 -maxrate 18M -bufsize 30M -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
 -af "volume=$(python3 -c "print(-16-($I))")dB,aresample=192000,alimiter=limit=0.72:attack=2:release=80:level=false,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart "$1"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=size,bit_rate -of csv=p=0 "$1"
ffmpeg -hide_banner -i "$1" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tr -s ' '
