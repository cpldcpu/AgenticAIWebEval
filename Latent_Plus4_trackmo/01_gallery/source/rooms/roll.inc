; Every line picks its place in the picture with $FF1A/$FF1B (row) and $FF1F (line of the row): a drum, a card that turns over, a mirror.
; Colours still come row after row, so the colour maps lie in memory in the order in which the screen needs them.
; PART: 0 the frieze, 1 the portrait, 2 the bust. ENDBAR: its last bar + 1
        .include "room.inc"
        .export enter
        .ifndef TD_L            ; the program below is written for the drum's tables; TABS and MODE put in the ones wanted
TD_L    = $2000
TD_H    = $2000
TD_S    = $2000
        .endif
        .ifndef DD_A
DD_A    = $2000
        .endif
N       = 152
O       = 256-N
Y0      = 20
P       = $00                   ; per line, O-$FF: the place in the picture; 254: nothing, above it; 255: nothing, below it
EV      = $0400                 ; 0, or: the TED fetches colours in this line and the next: $FF14, low bits 6: a new row, 2: only the other half
LO1     = $0500
HI1     = $0600
SB1     = $0700
LO2     = $0800
HI2     = $0900
SB2     = $0A00
X07     = $0B00
D06     = $0C00                 ; $FF06 written in this line: a scroll that does not fit the next one
F06     = $0D00                 ; the one that fits, for EV
TSC     = $0E00                 ; the lines of a row with 6 turned into 7: at 6 the TED would go one row of colours on
        .ifndef BASE
BASE    = 96
        .endif
        .ifndef LEAD
LEAD    = 3
        .endif
        .ifndef KW
KW      = 0
        .endif
        .zeropage
t:      .res 2
cur:    .res 1
nd:     .res 1
lim:    .res 1
sr:     .res 1
m14:    .res 1
mu:     .res 1
ml:     .res 1
ev6:    .res 1
ev2:    .res 1
ln0:    .res 1
fr6:    .res 1
ln:     .res 1
tm:     .res 1
pt:     .res 2
sl:     .res 1
sh:     .res 1
rf:     .res 1
rr:     .res 1
we:     .res 1
ang:    .res 1
v16:    .res 1
cw:     .res 1                  ; lines of black above and below: the curtain
cd:     .res 1
; ---------------------------------------------------------------- the picture
        .segment "PAGED"
irq:    SAVE
        lda $ff1d
        clc
        adc #1
        cmp ln0
        bcc :+
        jmp late
:       lda m14
        sta $ff14
        lda b12
        ora fh
        sta $ff12
        lda v16
        sta $ff16
        ldx sr                  ; rows of colours to leave out above the window: one per line
        lda fr6
        sta $ff06
        lda ln0
        sta ln
frow:   clc
        adc #6
        and #7
        ora #$78
        sta tm
        lda ln
:       cmp $ff1d
        bne :-
        lda #0
        dex
        bmi :+
        lda #6
:       sta $ff1f
        lda tm
        sta $ff06
        inc ln
        lda ln
        cmp #14
        bne frow
        ldx #14
:       cpx $ff1d
        bne :-
        lda #$7f                ; colours of the first row in lines 15 and 16
        sta $ff06
        lda #0
        sta $ff1f
        ldx #Y0-3
:       cpx $ff1d
        bne :-
        lda #0
        sta $ff1f
        WASTE 26
        SYNC BASE, LEAD
        lda #$78+((Y0+4)&7)          ; still black: the loop switches the picture on with its first line
        sta $ff06
        ldx #O
        lda #0
        jmp kl
kend:   WASTE 12
        lda #$7f                ; no colours before line 7
        sta $ff06
        jsr play
        inc t
        bne :+
        inc t+1
:       jsr frame
        lda ln0
        sec
        sbc #2
        sta $ff0b
        STAMP
out:    LEAVE
late:   inc DBG+6
        lda $ff1d
        sta DBG+7
        jmp out
        .segment "KERNEL"
kl:     ldy P,x                 ; the row can be written long before the line begins
ka:     lda TD_L,y
        sta $ff1b
kb:     lda TD_H,y
        sta $ff1a
        sta $ff1f               ; right of the picture: 0-3; with 6 here the TED would go one row of colours on
        lda X07,x
        sta $ff07
        lda D06,x
        sta $ff06
kc:     lda TD_S,y
        sta $ff1f
        inx
        beq kx
        nop
        nop
        nop
        ldy EV,x
        beq kl
ke:     lda LO1,x               ; colours come in this line and the next
        sta $ff1b
        lda HI1,x
        sta $ff1a
        nop
        nop
        sty $ff1f               ; 6: one row of colours on
        sty $ff14
        lda F06,x
        sta $ff06
        ldy P+2,x
        lda SB1,x
        sta $ff1f
        lda LO2,x               ; the TED takes the bus: about 25 cycles are left of this line ...
        sta $ff1b
        lda HI2,x
        sta $ff1a
        lda SB2,x
        sta $ff1f
kd:     lda TD_L,y              ; ... and of this one
        sta $ff1b
kf:     lda TD_H,y
        sta $ff1a
kg:     lda TD_S,y
        sta $ff1f
        inx
        inx
        inx
        WASTE KW
        ldy EV,x
        bne ke
        jmp kl
kx:     jmp kend
        .assert >kl = >*, error, "page"
; ---------------------------------------------------------------- the next picture
        .code
frame:  lda #0                  ; no fetches yet
        .repeat N, I
        sta EV+O+I
        .endrepeat
        lda cw                  ; the curtain moves two lines in each picture
        clc
        adc cd
        cmp #N/2+1
        bcs :+
        sta cw
:       .if PART = 0
        jmp move
        .elseif PART = 1
        jmp move
        .else
        jmp move
        .endif
.macro TABS l,h,s
        SETW ka+1, l
        SETW kd+1, l
        SETW ta+1, l
        SETW td+1, l
        SETW kb+1, h
        SETW kf+1, h
        SETW tb+1, h
        SETW te+1, h
        SETW kc+1, s
        SETW kg+1, s
        ldx #0
:       lda s,x
        cmp #6
        bne :+
        lda #7
:       sta TSC,x
        inx
        bne :--
.endmacro
.macro MODE dt, et, u, l        ; places -> half rows, their last lines, the two colour maps
        SETW da+1, dt
        SETW db+1, dt
        SETW dc+1, dt
        SETW ea+1, et
        SETW eb+1, et
        lda #>(u)
        sta mu
        lda #>(l)
        sta ml
        ora #2
        sta ev2
        lda #>(u)
        ora #6
        sta ev6
.endmacro
        .if PART = 0
; ---- the drum
move:   ldx t
        clc
        lda rf
        adc VEL,x
        sta rf
        lda rr
        adc VELH,x
        cmp #160
        bcc @ok
        cmp #208
        bcs :+
        sbc #159                ; carry is clear: 160
        jmp @ok
:       adc #159                ; carry is set: 160
@ok:    sta rr
        sta @r+1
        cmp #80
        bcc :+
        jmp @bb
:       MODE DD_A, E_F, GA_U, GA_L
        jmp @g
@bb:    MODE DD_B, E_B, GB_U, GB_L
@g:     ldx #0
        clc
@l:     .repeat 4, I
        lda ASIN+I,x
        .if I = 0
@r:     adc #0
        .else
        adc rr
        .endif
        sta P+O+I,x
        .endrepeat
        inx
        inx
        inx
        inx
        cpx #N
        bcc @l
        jmp curtain
        .elseif PART = 1
; ---- the card
move:   lda t                   ; it rests, turns over, rests, turns back
        tax
        lda ANGLE,x
        sta ang
        and #63
        bit ang
        bvc :+
        eor #63                 ; second and fourth quarter: backwards
:       sta tm
        tax
        lda C_LO,x
        sta pt
        lda C_HI,x
        sta pt+1
        ldx pt
        ldy pt+1
        .repeat 4, I
        stx .ident(.sprintf("c0%d",I))+1
        sty .ident(.sprintf("c0%d",I))+2
        stx .ident(.sprintf("c1%d",I))+1
        sty .ident(.sprintf("c1%d",I))+2
        stx .ident(.sprintf("c2%d",I))+1
        sty .ident(.sprintf("c2%d",I))+2
        stx .ident(.sprintf("c3%d",I))+1
        sty .ident(.sprintf("c3%d",I))+2
        .endrepeat
        lda ang
        asl                     ; carry: bit 7, minus: bit 6
        bcc :+
        jmp ch2
:       bmi cq1
        ldx #0
        ldy #0
cl0:    .repeat 4, I
        .ident(.sprintf("c0%d",I)): lda CARD,y
        sta P+O+I,x
        iny
        .endrepeat
        inx
        inx
        inx
        inx
        cpx #N
        bne cl0
        jmp cfw
cq1:    ldx #0
        ldy #N-1
cl1:    .repeat 4, I
        .ident(.sprintf("c1%d",I)): lda CARD,y
        sta P+O+I,x
        dey
        .endrepeat
        inx
        inx
        inx
        inx
        cpx #N
        bne cl1
        jmp crv
ch2:    bmi cq3
        ldx #0
        ldy #0
cl2:    .repeat 4, I
        lda #159
        sec
        .ident(.sprintf("c2%d",I)): sbc CARD,y
        sta P+O+I,x
        iny
        .endrepeat
        inx
        inx
        inx
        inx
        cpx #N
        bne cl2
        jmp crv
cq3:    ldx #0
        ldy #N-1
cl3:    .repeat 4, I
        lda #159
        sec
        .ident(.sprintf("c3%d",I)): sbc CARD,y
        sta P+O+I,x
        dey
        .endrepeat
        inx
        inx
        inx
        inx
        cpx #N
        bne cl3
cfw:    lda tm
        cmp #30
        bcs *+5
        jmp cfh
        cmp #55
        bcc *+5
        jmp cgl
        MODE DC_FF, E_FF, RF_F, RF_F
        jmp curtain
crv:    lda tm
        cmp #30
        bcs *+5
        jmp crh
        cmp #55
        bcc *+5
        jmp cgl
        MODE DC_RF, E_RF, RR_F, RR_F
        jmp curtain
cfh:    MODE DC_F, E_F, RF_U, RF_L
        jmp curtain
crh:    MODE DC_R, E_R, RR_U, RR_L
        jmp curtain
cgl:    lda #>GLINT             ; nearly edge-on: one colour, nothing to fetch
        sta m14
        lda #0
        sta sr
        lda #7
        sta ln0
        lda #$7c
        sta fr6
        rts
        .else
; ---- the water
move:   lda t
        asl
        tax
        ldy BOB,x
        lda W_LO,y
        sta sl
        lda W_HI,y
        sta sh
        tya
        clc
        adc #71+O
        sta we
        ldx #O
        ldy #0
        tya
        clc
w_a:     sty P,x                 ; above: the picture, stretched so that it ends at the water
        inx
        adc sl
        bcc :+
        iny
:       iny
        cpx we
        bcc w_a
        clc
        lda #$1b
        sta X07-1,x
        sta X07-2,x
        sta X07-3,x
        lda t                   ; below: from there back up, with waves
        asl
        sta w_w+1
        lda #>WAVE
        clc
        sta w_w+2
        lda w_w+1
        adc #<WAVE
        sta w_w+1
        bcc :+
        inc w_w+2
        clc
:       lda fr
        sta w_s+1
        lda #>SWAY
        sta w_s+2
        lda w_s+1
        adc #<SWAY
        sta w_s+1
        bcc :+
        inc w_s+2
        clc
:       lda w_w+1
        sta wv0+1
        sta wv1+1
        sta wv2+1
        lda w_w+2
        sta wv0+2
        sta wv1+2
        sta wv2+2
        ldy #0
w_b:     lda DEP,y
w_w:     adc WAVE,y
        sta P,x
w_s:     lda SWAY,y              ; sideways: every second line
        sta X07,x
        sta X07+1,x
        sta X07+2,x
        sta X07+3,x
        iny
        inx
        beq curtain
        .repeat 3, I
        lda DEP,y
        .ident(.sprintf("wv%d",I)): adc WAVE,y
        sta P,x
        iny
        inx
        .if I < 2
        beq curtain
        .endif
        .endrepeat
        bne w_b
        .endif
; ---------------------------------------------------------------- black above and below
curtain:ldy cw
        beq sched
        lda #255
        ldx #0
        dey
:       dex
        sta P,x
        dey
        bpl :-
        ldy cw
        lda #254
        ldx #O
        dey
:       sta P,x
        inx
        dey
        bpl :-
; ---------------------------------------------------------------- which lines need new colours
sched:  ldy cw                  ; from the first line that can be seen on
        ldx P+O,y
da:     lda DD_A,x
        bpl :+
        lda #0
:       sta cur
        lsr
        sta sr
        lda mu
        bcc :+
        lda ml
:       sta m14
        lda #7                  ; the interrupt starts as late as the rows to leave out allow
        ldx sr
        cpx #7
        bcc :+
        lda #13
        sbc sr
:       sta ln0
        adc #5                  ; carry as it comes: 5 or 6 more, both fit no line soon
        and #7
        ora #$78
        sta fr6
        lda #O+2
        sta lim
        lda cw
        clc
        adc #O
        tay
        bne sl1
bk:     ldx cur                 ; no colours for this place now: the nearest one that has them
eb:     lda E_F,x
        sta P,y
nx:     iny
        beq sx
sl1:    ldx P,y
db:     lda DD_A,x
        cmp cur
        bne dif
        iny
        beq sx
        ldx P,y
dc:     lda DD_A,x
        cmp cur
        bne dif
        iny
        bne sl1
sx:     rts
dif:    bcc bk
        cpy lim
        bcc bk
        tax
        bmi nx                  ; below the card
        cpy #254
        bcs bk
        inc cur
        cpx cur
        bne jump
        lsr
        lda ev6
        bcc :+
        lda ev2
:       sta EV-1,y
rest:   ldx <(P-1),y
ta:     lda TD_L,x
        sta LO1-1,y
tb:     lda TD_H,x
        sta HI1-1,y
        lda TSC,x
        sta SB1-1,y
        ldx P,y
td:     lda TD_L,x
        sta LO2-1,y
te:     lda TD_H,x
        sta HI2-1,y
        lda TSC,x
        sta SB2-1,y
        tya
        adc #3                  ; carry: 0 or 1; one line more does not matter
        sta lim
        iny
        bne sl1
        rts
jump:   stx nd                  ; further on: the next row, its upper or lower half
        lda cur
        clc
        adc #1
        and #$fe
        sta cur
        cmp nd
        lda ev6
        bcs :+
        inc cur
        lda ml
        ora #6
:       sta EV-1,y
        ldx cur
        cpx nd
        beq :+
ea:     lda E_F,x
        sta P,y
:       clc
        jmp rest
; ---------------------------------------------------------------- called by the script
enter:  ldx #$40
        lda #0
:       sta $00,x
        inx
        bne :-
i0:     lda #0
        sta EV,x
        cpx #O
        bcc :+
        lda #254
        sta P,x
:       lda #$1b
        sta X07,x
        txa
        clc
        adc #<(Y0+3-O)
        and #7
        ora #$38
        sta D06,x
        txa
        clc
        adc #<(Y0-1-O)
        and #7
        ora #$38
        sta F06,x
        inx
        bne i0
        lda D06+$FF             ; the last line stays black: the loop's end would switch it off halfway
        ora #$40
        sta D06+$FF
        .if PART = 0
        TABS TD_L, TD_H, TD_S
        .elseif PART = 1
        TABS TC_L, TC_H, TC_S
        .else
        TABS TW_L, TW_H, TW_S
        MODE DD_A, E_F, GW_U, GW_L
        .endif
        lda #$08
        sta b12
        lda #GC
        sta v16
        lda #0
        sta $ff19
        sta $ff15
        lda #N/2
        sta cw
        lda #$fe
        sta cd
        jsr waitgo
        sei
        lda #$7f                ; on, but black: a picture that is off in line 0 gets no colours at all, and the loop would run ahead of the beam
        sta $ff06
        jsr frame
        SETW $fffe, irq
        lda ln0
        sec
        sbc #2
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        cli
        lda #ENDBAR-1
:       cmp mbar
        bne :-
        lda #9
:       cmp mrow
        bne :-
        lda #2
        sta cd
        lda #ENDBAR
:       cmp mbar
        bne :-
        jmp black
