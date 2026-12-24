; every variable in the zero page
        .zeropage
tp:     .res 2
; story.inc
sp:     .res 2                  ; next command
lastf:  .res 1
debt:   .res 1
cmdn:   .res 1                  ; steps left, step
cmdi:   .res 1
speed:  .res 1
cmdt:   .res 1                  ; what kind of step
quad:   .res 1                  ; heading: 0 east, 1 south, 2 west, 3 north
along:  .res 1
across: .res 1
nx:     .res 2
figure: .res 1
; load.inc
from:   .res 2
to:     .res 2
uc:     .res 1
fog:    .res 1
fogmask:.res 1
loading:.res 1
palq:   .res 4
palnow: .res 1
dim:    .res 1
dimgoal:.res 1
dimnow: .res 1
dimtick:.res 1
litnow: .res 1
texnow: .res 3
; text.inc
twant:  .res 1                  ; text wanted ($ff none), text that is in the sprites
tnow:   .res 1
bright: .res 1
tcolu:  .res 1                  ; letter that is copied, $80: none
tfirst: .res 1
tlen:   .res 2
cr:     .res 2
tx:     .res 2
; figure.inc
fc:     .res 1                  ; middle column
fs:     .res 1
fw:     .res 1
fh:     .res 1
fr:     .res 1
dst:    .res 2
; music.inc
msec:   .res 1                  ; part that is wanted ($ff: silence), part that plays
mcur:   .res 1
mtick:  .res 1
mtick2: .res 1
mspd:   .res 1
mflag:  .res 1
mp:     .res 2
mt:     .res 2
vol:    .res 1
volgoal:.res 1
cutoff: .res 1
cutgoal:.res 1
mshep:  .res 1
mbell:  .res 1
roomnow:.res 1
