#!/bin/bash
# enc_seg.sh IDX START_FRAME NFRAMES
cd /workspace/work/ep01video
ffmpeg -loglevel error -y -framerate 30 -start_number $2 -i frames/%06d.jpg -frames:v $3 -vf "eq=contrast=1.05:saturation=1.1,format=yuv420p" -c:v libx264 -preset superfast -crf 21 -r 30 seg_$1.mp4 && echo "seg $1 ok"
