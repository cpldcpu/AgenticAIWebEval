# bash film.sh parts-dir : joins p0..p2.mkv from video.mjs with the captions and new.wav to media/latewood.mp4 (1440p)
# and small.mp4 (1080p) in the parts directory
D=$1
F="fontfile='C\:/Windows/Fonts/georgia.ttf':fontcolor=white:x=(w-text_w)/2:fontsize=w*.04"
A="alpha='if(lt(t,4),max(0,(t-2)/2),max(0,1-(t-9)/2))':enable='between(t,2,11)'"
B="alpha='max(0,min(1,(t-113)/2))':enable='gte(t,113)'"
printf "file p0.mkv\nfile p1.mkv\nfile p2.mkv\n" >$D/list.txt
V="drawtext=text='LATEWOOD':y=h*.7:$F:$A,drawtext=text='CLAUDE OPUS 5.6':y=h*.7:$F:$B,drawtext=text='LATENT 2026':y=h*.7+w*.048:$F:$B"
ffmpeg -y -loglevel error -f concat -safe 0 -i $D/list.txt -i $D/../new.wav -filter_complex "[0:v]$V,split[a][b];[b]scale=1920:1080:flags=lanczos[c]" \
 -map "[a]" -map 1:a -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t 120 media/latewood.mp4 \
 -map "[c]" -map 1:a -c:v libx264 -preset slow -b:v 1600k -maxrate 3500k -bufsize 7000k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -t 120 $D/small.mp4
ls -l media $D
