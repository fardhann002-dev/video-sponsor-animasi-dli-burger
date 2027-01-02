# finish.sh framesDir sound.wav out.mp4 : frames + sound -> H.264 60 fps for Reels
I=$(ffmpeg -hide_banner -i $2 -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
ffmpeg -v error -y -framerate 60 -i $1/%05d.jpg -i $2 -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset ${P:-fast} -crf 19 -maxrate ${M:-11}M -bufsize 18M -g 60 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
 -af "volume=$(python3 -c "print(-15-($I))")dB,aresample=192000,alimiter=limit=0.72:attack=2:release=80:level=false,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=size,bit_rate -of csv=p=0 "$3"
ffmpeg -hide_banner -i "$3" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tr -s ' '
