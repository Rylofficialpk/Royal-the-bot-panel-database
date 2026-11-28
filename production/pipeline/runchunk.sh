#!/bin/bash
# usage: runchunk.sh A B  -> renders frames [A,B) seconds with 2 workers
cd /workspace/work/ep01video
A=$1; B=$2; M=$(python3 -c "print(($A+$B)/2)")
python3 render_full.py frames $A $M &
python3 render_full.py frames $M $B &
wait
echo "chunk $A-$B done $(ls frames | wc -l)"
