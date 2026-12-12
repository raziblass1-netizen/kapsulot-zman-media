source /home/claude/bvenv/bin/activate
cd /home/claude/en001/scripts
for k in "$@"; do python -I shots.py -- $k /home/claude/en001/frames 20 2>&1 | grep -E "SHOT|Error|Traceback|line [0-9]+" ; done
echo ALLDONE
