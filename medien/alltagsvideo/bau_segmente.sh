set -e
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -an"
# seg <name> <quelle> <ss> <to> <tempo> <karte|-> <ein> <aus>
seg(){ D=${D:-0.35}; n=$1; src=$2; ss=$3; to=$4; sp=$5; k=$6; a=$7; b=$8
 if [ "$k" = "-" ]; then
  ffmpeg -v error -y -ss $ss -to $to -i $src -vf "setpts=(PTS-STARTPTS)/$sp,fps=30,format=yuv420p" $ENC tmp_$n.mp4
 else
  ffmpeg -v error -y -ss $ss -to $to -i $src -loop 1 -i ${k}_maske.png -loop 1 -i $k.png -filter_complex "\
[0:v]setpts=(PTS-STARTPTS)/$sp,fps=30,split[base][b2];\
[b2]boxblur=30:3,eq=brightness=-0.20:saturation=1.1[bl];\
[1:v]format=gray,fade=t=in:st=$a:d=$D,fade=t=out:st=$b:d=0.35[m];\
[bl][m]alphamerge[glas];[base][glas]overlay=shortest=1[g];\
[2:v]format=rgba,fade=t=in:st=$a:d=$D:alpha=1,fade=t=out:st=$b:d=0.35:alpha=1[t];\
[g][t]overlay=shortest=1,format=yuv420p" $ENC tmp_$n.mp4
 fi
 mv tmp_$n.mp4 $n.mp4; }
seg s1 gesicht.mp4 3.5 4.9 1 hook 0 5
D=0.01 seg s2 ablauf2.mp4 0.5 3.25 1.25 hook 0 0.9
D=0.35 seg s3 ablauf2.mp4 3.25 12.75 1.25 p0 0.15 7.25
seg s4 ablauf2.mp4 12.75 23.75 1.25 p1 0.15 8.4
seg s5 ablauf2.mp4 23.75 38.4 1.25 p2 0.15 8.7
# Schluss: Fertig-Clip mit Karte, dann weiche Blende zur Endkarte (in einer Datei)
ffmpeg -v error -y -ss 4.9 -to 11.0 -i gesicht.mp4 -loop 1 -i fertig_maske.png -loop 1 -i fertig.png -loop 1 -t 3.6 -framerate 30 -i ende.png -filter_complex "\
[0:v]setpts=PTS-STARTPTS,fps=30,split[base][b2];[b2]boxblur=30:3,eq=brightness=-0.20:saturation=1.1[bl];\
[1:v]format=gray,fade=t=in:st=0.3:d=0.35[m];[bl][m]alphamerge[glas];[base][glas]overlay=shortest=1[g];\
[2:v]format=rgba,fade=t=in:st=0.3:d=0.35:alpha=1[t];[g][t]overlay=shortest=1,format=yuv420p,settb=1/30[c];\
[3:v]scale=1080:1920,fps=30,format=yuv420p,settb=1/30[e];[c][e]xfade=transition=fade:duration=0.5:offset=5.6,format=yuv420p" $ENC tmp_s6.mp4 && mv tmp_s6.mp4 s6.mp4
printf "file '%s'\n" s1.mp4 s2.mp4 s3.mp4 s4.mp4 s5.mp4 s6.mp4 > liste.txt
ffmpeg -v error -y -f concat -safe 0 -i liste.txt -c copy bild.mp4
ffmpeg -v error -y -i bild.mp4 -i musik3.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart tmp_final.mp4 && mv tmp_final.mp4 ausgabe.mp4
