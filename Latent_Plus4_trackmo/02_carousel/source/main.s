; CAROUSEL. The picture is drawn from the interrupt, the main program loads and unpacks.
; While the table stands still only one of the 25 pictures is needed: it is put aside, and the next world is unpacked over the others.
; $0200 loader | $0300 SQ | $0400 COSM | $0500 PLUM | $0600 PCHR | $0700 faces | $0800 colours 0 | $1000 program | T tables of the world
; $2000, $4000 bitmaps | $6000 colours 1 | $6800 unrolled row | $7100 patterns, pictures, next tables | $F400 loader, unpacker, music
        .setcpu "6502X"
LDSPLIT = 1
        .include "tab.inc"
        .import decrunch, __RES_LOAD__, __UNROLL_LOAD__, __CODE_LOAD__
        .export get_crunched_byte, start, frame, drvmax
PACE    = 4
NPAIR   = 216
NKMAX   = 12
NSTEP   = 28
T       = $2000-TLEN                    ; classes, first column of each row, directions, kinds, pairs, sun, light
TNEW    = $F400-TLEN
SNEW    = TNEW-SLEN               ; the next world's song and script
rowa    = T+1
dirs    = T+26
kinds   = T+66
paira   = T+106
pairb   = T+106+NPAIR
sunaz   = T+106+2*NPAIR
l_c0    = sunaz+NSTEP
l_amp   = l_c0+NSTEP*NKMAX
l_amb   = l_amp+NSTEP*NKMAX
l_thr   = l_amb+NSTEP*NKMAX
l_hue   = l_thr+NSTEP*NKMAX
        .assert l_hue+NSTEP*NKMAX = $2000, error, "tables"
PAT     = $7100
plane0  = PAT
plane1  = PAT+$200
plane2  = PAT+$400
plane3  = PAT+$600
plane4  = PAT+$800
plane5  = PAT+$a00
plane6  = PAT+$c00
plane7  = PAT+$e00
piclo   = PAT+$1000
pichi   = piclo+25
patlo   = piclo+50
pathi   = piclo+75
bnklo   = piclo+100
bnkhi   = piclo+125
lstlo   = piclo+150
lsthi   = piclo+175
SQ      = $0300
COSM    = $0400
PLUM    = $0500
PCHR    = $0600
FL2     = PLUM+NPAIR
FH2     = PCHR+NPAIR
OLD     = $0700
CHG     = $0728
WX      = $0130                 ; the weather: NP flakes or drops
NP      = 20
wc      = WX                    ; column, line, dots
wy      = WX+NP
wm      = WX+2*NP
oc      = WX+3*NP               ; where they were in either bitmap; column $FF: not drawn
oy      = WX+5*NP
FLHI    = $0750
FLLO    = $0778
FHHI    = $07a0
FHLO    = $07c8
DBG     = $0120                 ; frame(2) pictures(2) view step orbit late | shown: view step orbit world | loaded, still, lines of the last drawing (2)
        .segment "ZEROPAGE": zeropage
ld_src: .res 2
ld_cnt: .res 1
ld_x:   .res 1
        .res 2
        .res 10                         ; $08: the unpacker
src:    .res 2
lp:     .res 2
cp:     .res 2
d:      .res 16                 ; the eight lines of a cell
base:   .res 2
pc0:    .res 2
pamp:   .res 2
pamb:   .res 2
pthr:   .res 2
phue:   .res 2
lst:    .res 2
lbase:  .res 2
hp:     .res 2
hx:     .res 1
half:   .res 1
jumpt:  .res 2
n:      .res 1
rows:   .res 1
view:   .res 1
step:   .res 1
orbit:  .res 1
mir:    .res 1
ang:    .res 1
cls:    .res 1
val:    .res 1
amp:    .res 1
buf:    .res 1                  ; the buffer being drawn, 0 or 1
flip:   .res 1
due:    .res 1
seg:    .res 1
left:   .res 1
tick:   .res 1

busy:   .res 1
rown:   .res 1
ofs:    .res 1
ofh:    .res 1
front:  .res 1
pl:     .res 2
pc:     .res 2
pnl:    .res 2
pnh:    .res 2
ph:     .res 2
cmd:    .res 1
still:  .res 1
loaded: .res 1
mapp:   .res 1                          ; page of the map put aside
bmb:    .res 1                          ; $FF12: bitmap
fh:     .res 1                          ;        high bits of voice 1
world:  .res 1
shw:    .res 1
mt:     .res 1
ms:     .res 1
mbar:   .res 1
age:    .res 1
loud:   .res 1
wid:    .res 1                          ; weather
wnew:   .res 1
wofs:   .res 1
wpg:    .res 1
yl:     .res 1
th:     .res 1                          ; thunder: frames left
fd:     .res 1                          ; music: how much quieter
fade:   .res 1
mon:    .res 1
q0:     .res 2
q1:     .res 2
wh:     .res 1
p0:     .res 2
p1:     .res 2
zpend:

        .segment "INIT"
start:  ldx #0                          ; the parts go to their places; the high one after the ROM's last use
:       lda __RES_LOAD__,x
        sta $1000,x
        inx
        bne :-
        inc :- +2
        inc :- +5
        lda :- +5
        cmp #$20
        bne :-
:       lda __UNROLL_LOAD__,x
        sta $6800,x
        inx
        bne :-
        inc :- +2
        inc :- +5
        lda :- +5
        cmp #$71
        bne :-
        jsr ld_init                     ; interrupts are off from here on
        sta $ff3f
        ldx #0
        stx $ff06
        stx $ff19
        stx $ff15
:       lda __CODE_LOAD__,x
        sta $F400,x
        inx
        bne :-
        inc :- +2
        inc :- +5
        lda :- +5
        cmp #$FD
        bne :-
:       lda sq0,x
        sta SQ,x
        lda cos0,x
        sta COSM,x
        lda #0
        .repeat 11, I                   ; tables of colours, first colour memory
        sta $0500+I*$100,x
        .endrepeat
        .repeat 8, I
        sta $6000+I*$100,x
        .endrepeat
        inx
        bne :-
        ldx #src
:       sta $00,x
        inx
        cpx #<zpend
        bne :-
        ldx #NP-1
:       lda wc0,x
        sta wc,x
        lda wy0,x
        sta wy,x
        lda wm0,x
        sta wm,x
        lda #$ff
        sta oc,x
        sta oc+NP,x
        dex
        bpl :-
        lda #0
        ldx #15
:       sta DBG,x
        dex
        bpl :-
        sta $ff11
        lda #1
        sta mt
        lda #$ff
        sta $ff0c
        sta $ff0d
        sta ms
        lda #3                          ; the first thing: wait for a world
        sta cmd
        lda #$08
        sta bmb
        sta $ff12
        sta $ff14
        sta $ff07
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #204
        sta $ff0b
        lda #$02
        sta $ff0a
        lda $ff09
        sta $ff09
        lda #$3b
        sta $ff06
        cli
        jmp loadall
        .include "load.inc"
        .segment "INIT"
drvcode:.incbin "drive.bin"
drv51:  .incbin "drive51.bin"
drvmax  = 832
        .include "math.inc"
wc0:
        .repeat NP, I
        .byte (I*17) .mod 40
        .endrepeat
wy0:
        .repeat NP, I
        .byte ((I*76) .mod 200) & $fc
        .endrepeat
wm0:
        .repeat NP, I
        .byte $c0>>((I&3)*2)
        .endrepeat

; ---------------------------------------------------------------- the main program: loads
        .segment "RES"
loadall:
        ldx #WORLDS
@next:  stx nleft
        jsr decrunch
        inc loaded
:       lda loaded                      ; until the world on the table has changed
        bne :-
:       lda still                       ; and until the table stands still again
        beq :-
        ldx nleft
        dex
        bne @next
@done:  jmp @done                       ; the last world stays
nleft:  .byte 0
get_crunched_byte:                      ; the unpacker needs carry and overflow as they were
        php
        jsr ld_get
        plp
        rts

; ---------------------------------------------------------------- every frame: music, new picture; then drawing, which later interrupts may interrupt
irq:    pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
frame:  inc DBG
        bne :+
        inc DBG+1
:       lda flip
        beq @nof
        lda DBG
        cmp due
        bmi @nof
        lda buf
        bne @one
        ldx #$08
        ldy #$08
        bne @set
@one:   ldx #$10
        ldy #$60
@set:   sty $ff14
        lda still                       ; then the bitmap stays, only the colours change
        bne *+4
        stx bmb
        lda buf
        eor #1
        sta buf
        lda #0
        sta flip
        lda due
        clc
        adc #PACE
        sta due
        inc DBG+2
        bne :+
        inc DBG+3
:       ldx #2
:       lda DBG+4,x
        sta DBG+8,x
        dex
        bpl :-
        lda world
        sta DBG+11
        lda still
        sta DBG+13
@nof:
@m:     lda loaded
        sta DBG+12
        jsr music
        lda bmb
        ora fh
        sta $ff12
        lda busy
        ora flip
        bne @out
        inc busy
        cli
        jsr picture
        sei
        dec busy
@out:   pla
        tay
        pla
        tax
        pla
        rti

picture:lda cmd
        beq @draw
        cmp #3
        bne :+
@keep:  lda loaded
        beq @wait
        jsr swap
        jmp @draw
@wait:  lda DBG                         ; nothing on the table yet
        clc
        adc #1
        sta due
        rts
:       cmp #4
        beq @keep
        jsr aside
@draw:  lda #0
        sta cmd
        jsr weather
        lda DBG
        sta t0
        lda still
        beq :+
        jsr stand
        jmp :++
:       jsr colours
        jsr allpairs
        jsr draw
:
        lda DBG                         ; behind the plan?
        cmp due
        bmi :+
        inc DBG+7
        clc
        adc #1
        sta due
:       lda DBG
        sec
        sbc t0
        cmp DBG+14                      ; most frame changes during a drawing
        bcc :+
        sta DBG+14
:       lda view
        sta DBG+4
        lda step
        sta DBG+5
        lda orbit
        sta DBG+6
        jsr advance
        inc flip
        rts
t0:     .byte 0

        .segment "HI"
; The table stands still. For each pair or face a chain of the cells where it appears is laid out in the bitmap that is not shown:
; +$000 next cell (low), +$400 next cell (high, $FF: end), +$800 first cell (low), +$900 (high), +$A00 the picture's list of pairs
aside:  ldx #$20
        lda buf                         ; the free one; the other is on the table
        beq :+
        ldx #$40
:       stx mapp
        ldy #0
        sty p1
        sty pnl
        sty pnh
        sty ph
        sty pl
        sty pc
        txa
        clc
        adc #9
        sta p1+1
        lda #$ff
:       sta (p1),y                      ; no cells yet
        iny
        bne :-
        ldx view
        jsr stored
        lda piclo,x
        sta p0
        lda pichi,x
        sta p0+1
        lda lstlo,x
        sta lst
        lda lsthi,x
        sta lst+1
        inc p1+1
:       lda (lst),y
        sta (p1),y
        iny
        bpl :-
        sty lst                         ; from now on the copy
        lda #0
        sta lst
        lda p1+1
        sta lst+1
        lda #0
        sta lbase
        sta lbase+1
        sta rown
@row:   ldx rown
        lda rowa,x
        cmp #20
        bcc *+5
        jmp @nrow
        asl
        sta n
        lda #40
        sec
        sbc n
        sta n                           ; cells in this row
        lda lbase
        ldy lbase+1
        clc
        adc rowa,x
        bcc :+
        iny
:       ldx view                        ; mirrored: from the other end
        cpx #25
        bcc :+
        clc
        adc n
        bcc *+3
        iny
        sec
        sbc #1
        bcs :+
        dey
:       sta ofs
        sty ofh
@cell:  ldy #0
        lda (p0),y
        tax
        inc p0
        bne :+
        inc p0+1
:       lda mapp
        clc
        adc #8
        sta ph+1
        txa
        tay
        lda (ph),y                      ; first cell so far becomes the next one of this
        sta val
        inc ph+1
        lda (ph),y
        sta cls
        lda ofh
        sta (ph),y
        dec ph+1
        lda ofs
        sta (ph),y
        lda mapp
        clc
        adc ofh
        sta pnl+1
        adc #4
        sta pnh+1
        ldy ofs
        lda val
        sta (pnl),y
        lda cls
        sta (pnh),y
        lda view
        cmp #25
        bcs @left
        inc ofs
        bne :+
        inc ofh
:       jmp @nc
@left:  lda ofs
        bne :+
        dec ofh
:       dec ofs
@nc:    dec n
        bne @cell
@nrow:  lda lbase
        clc
        adc #40
        sta lbase
        bcc :+
        inc lbase+1
:       inc rown
        lda rown
        cmp #25
        beq :+
        jmp @row
:       inc still
        ldx #39                         ; the colour memory not shown holds another picture: write all of it
        lda #1
:       sta CHG,x
        dex
        bpl :-
        rts

; one picture of the still table. The colour memory not shown is two pictures old: it needs what has changed in this picture and in the last
stand:  ldx #39
:       lda CHG,x
        sta OLD,x
        lda #0
        sta CHG,x
        dex
        bpl :-
        jsr colours
        ldx #39
:       lda CHG,x                       ; bit 7: now or last time
        ora OLD,x
        beq *+4
        lda #$80
        ora CHG,x
        sta CHG,x
        dex
        bpl :-
        ldx #$08
        lda buf
        beq :+
        ldx #$60
:       stx front
        ldx #39
@f:     lda CHG,x
        beq @nf
        stx n
        lda FL2,x
        sta val
        lda FH2,x
        sta amp
        txa
        clc
        adc #NPAIR
        jsr chain
        ldx n
@nf:    dex
        bpl @f
        ldy #0
        lda (lst),y
        tay
@p:     lda (lst),y
        tax
        sty n
        ldy paira,x
        lda CHG,y
        ldy pairb,x
        ora CHG,y
        beq @np
        ldy paira,x
        lda FLHI,y
        sta val
        lda FHLO,y
        ldy pairb,x
        ora FHHI,y
        sta amp
        lda val
        ora FLLO,y
        sta val
        txa
        jsr chain
@np:    ldy n
        dey
        bne @p
        ldx #39
:       lda CHG,x
        and #$7f
        sta CHG,x
        dex
        bpl :-
        rts

chain:  tay                             ; A = pair or face; val, amp = its two bytes
        lda mapp
        clc
        adc #9
        sta ph+1
        lda (ph),y
        cmp #$ff
        beq @end
        tax
        dec ph+1
        lda (ph),y
        tay
@hi:    stx ofh
        txa
        clc
        adc front
        sta pl+1
        adc #4
        sta pc+1
        txa
        adc mapp
        sta pnl+1
        adc #4
        sta pnh+1
@c:     lda val
        sta (pl),y
        lda amp
        sta (pc),y
        lda (pnh),y
        tax
        lda (pnl),y
        tay
        cpx ofh
        beq @c
        cpx #$ff
        bne @hi
@end:   rts

        .segment "RES"
swap:   lda #<TNEW                      ; the new world's tables
        sta p0
        lda #>TNEW
        sta p0+1
        lda #<T
        sta p1
        lda #>T
        sta p1+1
        ldy #0
        ldx #>(TLEN-1)+1
:       lda (p0),y
        sta (p1),y
        iny
        bne :-
        inc p0+1
        inc p1+1
        dex
        beq @end
        cpx #1
        bne :-
:       lda (p0),y
        sta (p1),y
        iny
        cpy #<TLEN
        bne :-
@end:   ldy #0
:       lda SNEW,y
        sta SBLK,y
        iny
        bne :-
:       lda SNEW+$100,y
        sta SBLK+$100,y
        iny
        cpy #<SLEN
        bne :-
        lda cmd
        cmp #4
        bne @cl0
        jmp @ncl
@cl0:   lda #0                          ; both bitmaps empty: the weather needs clean ground
        tay
@cl:
        .repeat 32, I
        sta $2000+I*$100,y
        sta $4000+I*$100,y
        .endrepeat
        iny
        beq @ncl
        jmp @cl
@ncl:   ldx #2*NP-1
        lda #$ff
:       sta oc,x
        dex
        bpl :-
        sta ms
        ldx #0
        stx view
        stx orbit
        stx still
        stx loaded
        stx fd
        stx fade
        inx
        stx mt
        stx mon
        dex
        inc world
        jmp setseg

; ---------------------------------------------------------------- the script of the world, see show.py
advance:ldx seg
        lda view
        clc
        adc script+1,x
        cmp #48
        bcc :++
        lda script+1,x
        bpl :+
        lda #47
        .byte $2c
:       lda #0
:       sta view
        lda orbit
        clc
        adc script+5,x
        sta orbit
        inc tick
        lda tick
        cmp script+4,x
        bcc :+
        lda #0
        sta tick
        lda step
        clc
        adc script+3,x
        sta step
:       dec left
        bne sr
        lda script+7,x                  ; once more from there, if the next world is not loaded yet
        beq :+
        ldy loaded
        bne :+
        tax
        dex
        jmp setseg
sr:     rts
:       txa
        clc
        adc #10
        tax
setseg: stx seg
        lda script,x
        sta left
        lda script+2,x
        sta step
        lda script+6,x
        sta cmd
        lda #0
        sta tick
        lda script+9,x
        beq sr
        lsr
        bne :+
        lda #64
        sta th
        rts
:       sta fade
        rts

; ---------------------------------------------------------------- the light: a colour for every face, then the bytes for every pair in use
ltlo:
        .repeat NSTEP, I
        .byte <(I*NKMAX)
        .endrepeat
lthi:
        .repeat NSTEP, I
        .byte >(I*NKMAX)
        .endrepeat
viewa:
        .repeat 48, I
        .byte I*256/48
        .endrepeat
        .macro TABPTR p, t
        lda #<t
        clc
        adc ltlo,x
        sta p
        lda #>t
        adc lthi,x
        sta p+1
        .endmacro
colours:
        ldx step
        TABPTR pc0, l_c0
        TABPTR pamp, l_amp
        TABPTR pamb, l_amb
        TABPTR pthr, l_thr
        TABPTR phue, l_hue
        ldy view
        lda viewa,y
        and rotm
        sec
        sbc sunaz,x
        sec
        sbc orbit
        sta ang
        lda #0
        cpy #25
        bcc :+
        lda #$ff
:       sta mir
        ldx T
        dex
@face:  stx cls
        ldy kinds,x
        lda mir                 ; carry = mirrored: -direction is its complement + 1
        cmp #1
        lda dirs,x
        eor mir
        adc ang
        tax
        lda (pamp),y
        sta amp
        lda COSM,x
        bmi @neg
        clc                     ; amp*cos/128 = sq(amp+cos) - sq(|amp-cos|)
        adc amp
        tax
        lda SQ,x
        sta val
        txa                     ; amp+cos - 2*amp = cos-amp
        sec
        sbc amp
        sbc amp
        bcs :+
        eor #$ff
        adc #1
:       tax
        lda val
        sec
        sbc SQ,x
        clc
        adc (pc0),y
        jmp @have
@neg:   and #$7f
        clc
        adc amp
        tax
        lda SQ,x
        sta val
        txa
        sec
        sbc amp
        sbc amp
        bcs :+
        eor #$ff
        adc #1
:       tax
        lda val
        sec
        sbc SQ,x
        sta val
        lda (pc0),y
        sec
        sbc val
        bcs @have
        lda #0
@have:  sta val
        lda (pthr),y            ; lit when value > threshold: carry clear
        cmp val
        lda (phue),y
        bcs @shade
        lsr
        lsr
        lsr
        lsr
        bpl @hue
@shade: and #$0f
@hue:   ldx cls
        sta FHLO,x
        asl
        asl
        asl
        asl
        sta FHHI,x
        ora FHLO,x
        cmp FH2,x                       ; CHG: not 0 if the face's colour is a new one
        beq :+
        sta FH2,x
        inc CHG,x
:
        lda (pamb),y
        clc
        adc val
        bcc :+
        lda #$ff
:       tay
        lda LEVEL,y
        sta FLHI,x
        lsr
        lsr
        lsr
        lsr
        sta FLLO,x
        ora FLHI,x
        cmp FL2,x
        beq :+
        sta FL2,x
        inc CHG,x
:       dex
        beq :+
        jmp @face
:       rts

allpairs:
        ldx view
        jsr stored
        lda lstlo,x
        sta lst
        lda lsthi,x
        sta lst+1
        ldy #0
        lda (lst),y
        tay
@pair:  lda (lst),y             ; dots that are 0: paira, dots that are 1: pairb
        tax
        sty n
        ldy paira,x
        lda FLHI,y
        sta val
        lda FHLO,y
        ldy pairb,x
        ora FHHI,y
        sta PCHR,x
        lda val
        ora FLLO,y
        sta PLUM,x
        ldy n
        dey
        bne @pair
        rts

stored: cpx #25                 ; the stored picture for this direction: 48 - view in the second half
        bcc :+
        stx n
        lda #48
        sec
        sbc n
        tax
:       rts

edge:                                   ; y = place in the row; pattern and half of the library come from their own streams
pat:    ldx $ffff
        inc pat+1
        beq @page
@back:  asl half
        beq @more
@go:    bcs @one
        .repeat 8, I
        lda .ident(.sprintf("plane%d", I)),x
        sta (d+2*I),y
        .endrepeat
        rts
@one:   .repeat 8, I
        lda .ident(.sprintf("plane%d", I))+256,x
        sta (d+2*I),y
        .endrepeat
        rts
@page:  inc pat+2
        bne @back
@more:  sty n
        ldy hx
        lda (hp),y
        inc hx
        eor mir                         ; seen from the other side: the mirrored half
        ldy n
        sec
        rol
        sta half
        jmp @go

cross0: .repeat 8, I
        inc d+2*I+1
        .endrepeat
        rts
cross1: .repeat 8, I
        dec d+2*I+1
        .endrepeat
        rts

draw:   ldx view
        jsr stored
        lda piclo,x
        sta src
        lda pichi,x
        sta src+1
        lda patlo,x
        sta pat+1
        lda pathi,x
        sta pat+2
        lda bnklo,x
        sta hp
        lda bnkhi,x
        sta hp+1
@have:  lda #0
        sta hx
        sta base
        sta lbase
        sta rows
        lda #$80
        sta half
        ldx #$20
        ldy #$08
        lda buf
        beq :+
        ldx #$40
        ldy #$60
:       stx base+1
        sty lbase+1
        ldx #0
row:    lda rowa,x                      ; a = first used column; the row is 40-2a long and starts at position 2a
        cmp #20
        bcc :+
        jmp nextrow
:       asl
        sta n                           ; 2a
        asl
        asl
        sta val                         ; 8a
        lda src
        sec
        sbc n
        sta src
        bcs :+
        dec src+1
:       lda mir
        bne @m
        lda lbase                       ; row - a
        sec
        sbc rowa,x
        sta lp
        sta cp
        lda lbase+1
        sbc #0
        sta lp+1
        adc #3                          ; carry is set
        sta cp+1
        lda base
        sec
        sbc val
        sta d
        lda base+1
        sbc #0
        ldx n
        cpx #33                         ; a row that starts behind the page change
        bcc :+
        adc #0                          ; carry is set
:       jmp @set
@m:     lda lbase                       ; row + a
        clc
        adc rowa,x
        sta lp
        sta cp
        lda lbase+1
        adc #0
        sta lp+1
        adc #4
        sta cp+1
        lda base
        clc
        adc val
        sta d
        lda base+1
        adc #0
        ldx n
        cpx #9                          ; positions 39 to 32 come first, unless the row starts behind them
        bcs @set
        adc #1
@set:   .repeat 8, I
        sta d+2*I+1
        .endrepeat
        ldx d
        .repeat 7, I
        inx
        stx d+2*I+2
        .endrepeat
        ldx n
        lda mir
        bne :+
        lda ent0lo,x
        sta jumpt
        lda ent0hi,x
        jmp :++
:       lda ent1lo,x
        sta jumpt
        lda ent1hi,x
:       sta jumpt+1
        jmp (jumpt)
rowend: lda src
        clc
        adc #40
        sta src
        bcc nextrow
        inc src+1
nextrow:
        lda lbase
        clc
        adc #40
        sta lbase
        bcc :+
        inc lbase+1
:       lda base
        clc
        adc #<320
        sta base
        lda base+1
        adc #>320
        sta base+1
        inc rows
        ldx rows
        cpx #25
        beq :+
        jmp row
:       rts

; ---------------------------------------------------------------- the picture
; One byte per cell: below NPAIR a pair of faces, the cell also has a pattern; from NPAIR on one face only: both colours are the same
; and the bits below do not matter. The row is unrolled and always ends at position 39; a shorter row starts later.
        .macro CELLS M
        .repeat 40, I
        .ident(.sprintf("cel%d_%d", M, I)):
        .if I = 32-24*M                 ; into the other 256 bytes of the bitmap row
        .if M
        jsr cross1
        .else
        jsr cross0
        .endif
        .endif
        ldy #I
        lax (src),y
        lda PLUM,x
        .if M
        ldy #39-I
        .endif
        sta (lp),y
        lda PCHR,x
        sta (cp),y
        cpx #NPAIR
        bcs :+
        .if M
        ldy #<((39-I)*8)
        .else
        ldy #<(I*8)
        .endif
        jsr edge
:
        .endrepeat
        jmp rowend
        .endmacro

        .segment "UNROLL"
        CELLS 0
        CELLS 1
        .macro ENTRIES nm, M, hi
nm:     .repeat 40, I
        .if hi
        .byte >.ident(.sprintf("cel%d_%d", M, I))
        .else
        .byte <.ident(.sprintf("cel%d_%d", M, I))
        .endif
        .endrepeat
        .endmacro
        ENTRIES ent0lo, 0, 0
        ENTRIES ent0hi, 0, 1
        ENTRIES ent1lo, 1, 0
        ENTRIES ent1hi, 1, 1


; ---------------------------------------------------------------- a music box: voice 1 the tune, voice 2 broken chords, one volume for both
        .segment "HI"
        .code
        .segment "HI"
LEVEL:
        .include "level.inc"
music:  lda mon
        bne @on
        rts
@on:
        dec mt
        bne @env
        lda tempo
        sta mt
        inc ms
        lda ms
        cmp #96
        bcc :+
        lda #0
        sta ms
:       ldx #4                          ; loudness without a note of the tune
        ldy ms
        lda tune,y
        beq @hold
        tay
        lda flo,y
        sta $ff0e
        lda fhi,y
        sta fh
        ldx #0
@hold:  stx age
        lda ms
        ldx #0                          ; which bar, which of its six notes
        sec
:       sbc #6
        bcc :+
        inx
        bcs :-
:       adc #6
        tay
        lda arp,y
        sta loud
        txa
        asl
        asl
        ora loud
        tax
        ldy chord,x
        beq @env
        lda flo,y
        sta $ff0f
        lda fhi,y
        sta $ff10
@env:   lda fade                        ; one step quieter every eight frames
        beq :+
        inc fade
        lda fade
        and #7
        bne :+
        inc fd
:       ldx age
        cpx #15
        bcs :+
        inc age
:       lda vol,x
        sec
        sbc fd
        bcs :+
        lda #0
:       ora #$30
        ldx th
        beq :+
        dec th                          ; thunder: voice 2 becomes noise
        lda DBG
        asl
        asl
        eor th
        and #$3f
        sta $ff0f
        lda #3
        sta $ff10
        txa
        lsr
        lsr
        lsr
        ora #$50
:       sta $ff11
mrts:   rts
vol:    .byte 8,8,7,7,6,6,5,5,4,4,3,3,2,2,2,2

; ---------------------------------------------------------------- the weather, only in cells that no picture of the world uses: behind the table
weather:ldx seg
        lda script+8,x
        cmp wid
        beq :+
        sta wid
        lda #2
        sta wnew
:       lda wnew
        beq :+
        dec wnew
        jsr outer
:       ldx #$20                        ; the bitmap that will be seen; while the table stands still the one that is
        ldy #0
        lda still
        beq :+
        lda mapp
        eor #$60
        cmp #$20
        beq @w
        bne @w1
:       lda buf
        beq @w
@w1:    ldx #$40
        ldy #NP
@w:     stx wpg
        sty wofs
        ldx #NP-1
@p:     stx n
        txa
        clc
        adc wofs
        tax
        lda oc,x                        ; away with the old one
        bmi @new
        ldy oy,x
        jsr addr
        lda #0
        jsr plot
@new:   ldy wid
        bne :+
        ldx n
        txa
        clc
        adc wofs
        tax
        lda #$ff
        sta oc,x
        jmp @next
:       ldx n
        lda wy,x
        clc
        adc wdy,y
        cmp #200
        bcc :+
        sbc #200
        pha
        lda wc,x
        clc
        adc #13
        cmp #40
        bcc *+4
        sbc #40
        sta wc,x
        pla
:       and wya,y
        sta wy,x
        lda DBG+2                       ; the wind
        and #3
        cmp wdr,y
        bcs :+
        lsr wm,x
        lsr wm,x
        bcc :+
        lda #$c0
        sta wm,x
        inc wc,x
        lda wc,x
        cmp #40
        bcc :+
        lda #0
        sta wc,x
:       lda wy,x                        ; hidden by the world?
        tay
        lsr
        lsr
        lsr
        sta cls
        lda wc,x
        ldx cls
        cmp rowa,x
        bcc @see
        eor #$ff
        clc
        adc #40                         ; 39 - column
        cmp rowa,x
        bcc @see
        lda #$ff
        sta val
        bne @note
@see:   ldx n
        lda wc,x
        sta val
        jsr addr
        ldx n
        ldy wid
        lda wm,x
        and wma,y
        jsr plot
@note:  lda n
        tax
        ldy wy,x
        clc
        adc wofs
        tax
        lda val
        sta oc,x
        tya
        sta oy,x
@next:  ldx n
        dex
        bmi :+
        jmp @p
:       rts
wdy:    .byte 0,2,12,2,4                ; by kind of weather: speed, lines it may stand on, wind, dots, brightness, hue
wya:    .byte 0,$fe,$fc,$fe,$fe
wdr:    .byte 0,1,0,2,2
wma:    .byte 0,$ff,$aa,$ff,$ff
wl:     .byte 0,5,3,5,4
wu:     .byte 0,$10,$d0,$b0,$80
rlo:
        .repeat 25, I
        .byte <(I*320)
        .endrepeat
rhi:
        .repeat 25, I
        .byte >(I*320)
        .endrepeat
addr:   sta val                         ; A column, Y line
        tya
        and #7
        sta yl
        tya
        lsr
        lsr
        lsr
        tax
        lda val
        asl
        asl
        asl
        sta q0
        lda rhi,x
        adc wpg
        sta q0+1
        lda q0
        clc
        adc rlo,x
        sta q0
        bcc :+
        inc q0+1
:       rts
plot:   ldy yl                          ; two lines, rain four
        sta (q0),y
        iny
        sta (q0),y
        ldx wid
        cpx #2
        beq :+
        cmp #0                          ; what is wiped away may have been rain
        bne @r
        cpy #6
        bcs @r
:       iny
        sta (q0),y
        iny
        sta (q0),y
@r:     rts
outer:  ldy wid                         ; the colour of the cells around the world, in the colour memory not shown
        lda wl,y
        sta val
        lda wu,y
        sta amp
        ldy #$08
        lda buf
        beq :+
        ldy #$60
:       sty q0+1
        tya
        ora #4
        sta q1+1
        ldx #0
        stx q0
        stx q1
@r:     ldy rowa,x
        beq @n
        sty cls
        ldy #0
@l:     lda val
        sta (q0),y
        lda amp
        sta (q1),y
        iny
        cpy cls
        bne @l
        lda #40
        sec
        sbc cls
        tay
@m:     lda val
        sta (q0),y
        lda amp
        sta (q1),y
        iny
        cpy #40
        bne @m
@n:     lda q0
        clc
        adc #40
        sta q0
        sta q1
        bcc :+
        inc q0+1
        inc q1+1
:       inx
        cpx #25
        bne @r
        rts
        .include "freq.inc"
SBLK:                                   ; the world's song and script
tempo:  .res 1
rotm:   .res 1
arp:    .res 6
tune:   .res 96
chord:  .res 64
script: .res 160
        .assert * - SBLK = SLEN, error, "song and script"
