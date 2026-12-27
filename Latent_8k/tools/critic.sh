#!/bin/bash
# An outside critic looks at a finished draft. Always Claude Sonnet at medium effort, always a fresh session.
#   from Latent_8k, in Git Bash:  bash tools/critic.sh <introDir> <seconds> "<what it shows, one sentence>" [folder with reference photos]
# Renders frames of dev.html, gives the critic only those pictures (no readme, no source) and writes <introDir>/critique.md.
# Runs the Claude Code command line in WSL. The maker answers every finding in the same file.
D=${1%/}; L=$2; WHAT=$3; REF=$4; MODEL=${CRITIC_MODEL:-claude-sonnet-5-6}
[ -f "$D/dev.html" ] && [ -n "$L" ] && [ -n "$WHAT" ] || { sed -n 2,6p "$0"; exit 1; }
[ -f "$D/critique.md" ] && { echo "$D/critique.md exists already; move it away first"; exit 1; }
O=check/critic/$(basename "$D")_$(date +%m%d_%H%M); mkdir -p "$O/ref" || exit 1
at() { awk -v l="$L" -v n="$1" 'BEGIN{for(i=0;i<n;i++)printf "%s%.1f",i?",":"",l*(i+.5)/n}'; }
echo "rendering to $O"
node tools/shots.mjs "$D" "$O/overview.jpg" "$(at 24)" 640 4 > "$O/log.txt" 2>&1 &
node tools/shots.mjs "$D" "$O/still/" "$(at 10)" 1920 >> "$O/log.txt" 2>&1 & wait
for f in .15 .4 .65 .9; do t=$(awk -v l="$L" -v f=$f 'BEGIN{printf "%.1f",l*f}'); node tools/motion.mjs "$D" "$O/motion_$t.jpg" "$t" 6 2 960 >> "$O/log.txt" 2>&1; done
[ -n "$REF" ] && find "$REF" -maxdepth 1 -iname '*.jpg' -size -1500k | head -16 | while read -r f; do cp "$f" "$O/ref/"; done
[ -f "$O/overview.jpg" ] && [ "$(ls "$O/still" 2>/dev/null | wc -l)" -ge 8 ] || { echo "rendering failed"; tail -5 "$O/log.txt"; exit 1; }
cp feedback.md "$O/feedback.md"
cat > "$O/brief.md" <<B
You are a picky critic from outside: you light and shade pictures like this for a living, and you did not make this one.
The pictures in this folder are frames of an intro for a browser, $L seconds long, 8,192 bytes including the music.
What it shows: $WHAT

Open \`overview.jpg\`, every picture in \`still/\` (file names give the time in seconds), the \`motion_*.jpg\` strips (neighbouring
frames), and the photographs of the real thing in \`ref/\` if there are any. \`feedback.md\` lists what viewers objected to before.
You cannot hear the music and see no real motion; say nothing about either beyond what the strips show.

Write \`critique.md\`:
- One sentence: what works best, so that it is kept.
- **Findings**: at most five, worst first, numbered. For each: the time and the place in the frame, what is wrong, how the real thing
  looks (name the photograph if one shows it), and what you would do. Report only what you saw in a picture. Size is not an excuse
  and not your concern, but prefer changes that are cheap in code. If fewer than five things are wrong, list fewer.
- **Verdict**: release, or release after findings 1 to n.
Under each finding leave the line \`Maker: \` for the answer. No praise beyond the first sentence. At most 450 words.
B
W=$(cd "$O" && pwd -W | sed 's#^\(.\):#/mnt/\L\1#')
MSYS_NO_PATHCONV=1 wsl -e bash -lc "cd '$W' && claude -p 'Read brief.md in full and follow it.' --model $MODEL --effort medium --tools Read,Write,Glob --permission-mode acceptEdits --setting-sources project --strict-mcp-config --output-format stream-json --verbose < /dev/null > critic.jsonl 2> critic.err; echo exit \$?"
[ -s "$O/critique.md" ] || { echo "no critique written"; tail -3 "$O/critic.err"; exit 1; }
echo "pictures opened: $(grep -oE '"file_path":"[^"]+\.jpg"' "$O/critic.jsonl" | sort -u | wc -l) of $(find "$O" -name '*.jpg' | wc -l)"
{ echo "# Critique of $(basename "$D")"; echo; echo "By $MODEL at medium effort, $(date +%F), from frames only."; echo; cat "$O/critique.md"; } > "$D/critique.md"
echo "written: $D/critique.md"
