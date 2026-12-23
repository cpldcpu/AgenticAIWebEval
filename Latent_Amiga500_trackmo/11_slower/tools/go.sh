# go.sh frame...: build, capture, counters, sheet; stops if the build fails
F=$(IFS=,; echo "$*"); O=$(node tools/build.mjs 11_slower --fast 2>&1); echo "$O" | grep -E "rror|used"; echo "$O" | grep -q "^adf:" || exit 1
CAP_SET='AGNUS.REVISION=OCS' node ../Latent_Amiga500_40k/tools/capture.mjs 11_slower inspect $F 2>&1 | tail -1; python 11_slower/tools/dbgshow.py | tail -1; python 11_slower/tools/sheet.py "$@"
