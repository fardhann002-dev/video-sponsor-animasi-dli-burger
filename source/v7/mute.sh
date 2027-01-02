# mute.sh withSong.mp4 realsound.wav out.mp4 : same picture, only the real sound (for picking the song inside TikTok / Instagram)
I=$(ffmpeg -hide_banner -i $2 -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -af "volume=$(python3 -c "print(-18-($I))")dB,aresample=192000,alimiter=limit=0.72:attack=2:release=80:level=false,aresample=48000" -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
ffprobe -v error -show_entries stream=codec_name,r_frame_rate,nb_frames,duration -of csv=p=0 "$3"
