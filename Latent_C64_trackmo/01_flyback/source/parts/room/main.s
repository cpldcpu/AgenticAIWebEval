; FLYBACK, part ROOM: the end. A living room at night, painted by the beam; the light in it follows the television, which shows the credits.
; Then the television is switched off: the picture falls to a line, to a dot, and the cat turns round. run: never returns
        .include "res.inc"
        .include "bars.inc"
        .include "room.inc"
        .export run
TX      = 9
TY      = 4
TW      = 22
TH      = 13
scr     = $8C00
bm      = $A000
font    = $2200                         ; copied from the machine
        .zeropage
src:    .res 2
dst:    .res 2
dst2:   .res 2
lt:     .res 2                          ; next cell that gets the new light
f0:     .res 1
page:   .res 1
want:   .res 1
ps:     .res 1                          ; step within a page
phase:  .res 1
brow:   .res 1
cnt:    .res 1
tx_:    .res 1
ty_:    .res 1
tp:     .res 2                          ; text pointer
tm:     .res 1
eye:    .res 1
tailp:  .res 1
tdir:   .res 1
tt:     .res 1
spron:  .res 1
tmp:    .res 1
beam:   .res 2
        .segment "LOW"
vals:   .incbin "ro_val.bin"
logo:   .incbin "ro_logo.bin"
        .segment "EYES"
eyes:   .incbin "ro_eyes.bin"
        .segment "TAIL"
tails:  .incbin "ro_tail.bin"
        .segment "SCREEN"
        .res $400, 0
        .segment "BITMAP"
        .incbin "ro_bm.bin"
        .code
run:    jsr black
        sei
        lda #$31                        ; the machine's own letters
        sta $01
        ldx #0
:       lda $d000,x
        sta font,x
        lda $d100,x
        sta font+$100,x
        inx
        bne :-
        ldx #beam+1-src
        lda #0
:       sta src,x
        dex
        bpl :-
        lda #255
        sta page
        lda #$34
        sta $01
        jsr setpal0
        lda #$35
        sta $01
        lda $dd00
        and #$fc
        ora #1
        sta $dd00
        lda #$38
        sta $d018
        lda #$c8
        sta $d016
        ldx #7                          ; two sprites: the tail, then the eyes
:       lda sprv,x
        sta $d000,x
        dex
        bpl :-
        lda #0
        sta $d010
        sta $d017
        sta $d01b
        sta $d01c
        sta $d01d
        sta $d027
        sta $d028
        sta $d015
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #251
        sta $d012
        lda #1
        sta $d019
        lda #$3b
        sta $d011
        lda #$34
        sta $01
        cli
        jsr paint
        lda #1
        sta spron
        lda #<NLIT
        sta lt
        lda #>NLIT
        sta lt+1
main:   jsr frame
        ldx #2                          ; which page?
:       lda row
        cmp pgl,x
        lda row+1
        sbc pgh,x
        bcs :+
        dex
        bpl :-
        bmi main2
:       cpx page
        beq main2
        stx page
        lda #0
        sta ps
        sta lt
        sta lt+1
        jsr setpal
        lda txl,x
        sta tp
        lda txh,x
        sta tp+1
main2:  jsr light
        jsr bars
        jsr text
        lda row
        cmp #<R_off
        lda row+1
        sbc #>R_off
        bcc main
        jmp off
pgl:    .byte <(R_room+48), <(R_room+104), <(R_room+164)
pgh:    .byte >(R_room+48), >(R_room+104), >(R_room+164)
frame:  lda fr
:       cmp fr
        beq :-
        rts
; ---- the beam paints the room: five cells in every frame, three white ones ahead
paint:  lda #<scr
        sta dst
        lda #>scr
        sta dst+1
        lda #<vals
        sta src
        lda #>vals
        sta src+1
@f:     jsr frame
        ldx #5
@c:     ldy #0
        lda (src),y
        jsr colour
        sta (dst),y
        ldy #3
        lda #$11
        sta (dst),y
        inc src
        bne :+
        inc src+1
:       inc dst
        bne :+
        inc dst+1
:       lda dst+1
        cmp #>(scr + 1000)
        bne :+
        lda dst
        cmp #<(scr + 1000)
        beq @r
:       dex
        bne @c
        beq @f
@r:     lda #0
        ldx #4
:       sta scr+1000,x
        dex
        bpl :-
        rts
; a cell's value -> its two colours
colour: bmi @tv
        stx tmp
        tax
        lda pal,x
        ldx tmp
        rts
@tv:    lda #0
        rts
; ---- 32 cells get the light of the new page
light:  lda lt+1
        cmp #>NLIT
        bcc :+
        lda lt
        cmp #<NLIT
        bcs @r
:       ldx #32
        jsr light1
@r:     rts
light1: lda #<olo                       ; X cells
        clc
        adc lt
        sta src
        lda #>olo
        adc lt+1
        sta src+1
        lda #<ohi
        clc
        adc lt
        sta dst2
        lda #>ohi
        adc lt+1
        sta dst2+1
        lda #<ov
        clc
        adc lt
        sta @v+1
        lda #>ov
        adc lt+1
        sta @v+2
        stx cnt
        ldy #0
@l:     lda (src),y
        sta dst
        lda (dst2),y
        clc
        adc #>scr
        sta dst+1
@v:     ldx ov,y
        lda pal,x
        sty tmp
        ldy #0
        sta (dst),y
        ldy tmp
        iny
        inc lt
        bne :+
        inc lt+1
:       lda lt
        cmp #<NLIT
        lda lt+1
        sbc #>NLIT
        bcs @r
        dec cnt
        bne @l
@r:     rts
; ---- the light levels of page X: 16 pairs
setpal0:ldx #3
setpal: stx tmp
        txa
        asl
        asl
        sta f0
        ldy #15
@l:     tya
        and #3
        ora f0
        tax
        lda levels,x
        sta cnt
        tya
        lsr
        lsr
        ora f0
        tax
        lda levels,x
        asl
        asl
        asl
        asl
        ora cnt
        sta pal,y
        dey
        bpl @l
        ldx tmp
        rts
levels: .byte 0,6,14,3, 0,9,8,7, 0,11,5,13, 0,11,12,15, 0,0,0,6, 0,0,0,0
; ---- broad bars run through the picture on the tube, one row in every frame
bars:   lda page
        bmi @r
        ldx brow
        inx
        cpx #TH
        bcc :+
        ldx #0
        lda phase
        clc
        adc #1
        sta phase
:       stx brow
        jsr rowadr
        lda phase
        lsr
        clc
        adc brow
        and #7
        sta tmp
        lda page
        asl
        asl
        asl
        ora tmp
        tax
        lda barcol,x
        sta cnt
        ldy #TW-1
:       lda (src),y                     ; white or black in front
        ora cnt
        sta (dst),y
        dey
        bpl :-
@r:     rts
barcol: .byte 6,6,6,4,14,14,4,6, 9,9,2,8,8,2,9,9, 11,11,11,5,5,5,11,11
rowadr: lda tsl,x                       ; row X of the tube: screen in dst, front colours in src
        sta dst
        lda tsh,x
        sta dst+1
        lda tfl,x
        sta src
        lda tfh,x
        sta src+1
        rts
        .macro LH l, h, n, base, step
l:      .repeat n, I
        .byte <(base + I * step)
        .endrepeat
h:      .repeat n, I
        .byte >(base + I * step)
        .endrepeat
        .endmacro
        LH tsl, tsh, TH, (scr + TY * 40 + TX), 40
        LH tfl, tfh, TH, front, TW
        LH tbl, tbh, TH, (bm + TY * 320 + TX * 8), 320
; ---- step ps of a page: 0-12 wipe a row, then the letters, one in every frame
text:   lda page
        bmi @r
        ldx ps
        cpx #TH
        bcs @type
        inc ps
        jmp wipe
@type:  bne @go                         ; first page: the title before the text
        inc ps
        lda #0
        sta tx_
        lda page
        bne @r
        lda #TW
        sta tm
@r:     rts
@go:    lda page
        bne :+
        lda tm
        beq :+
        dec tm
        jmp title
:       ldy #0
        lda (tp),y
        cmp #255                        ; the end
        beq @r
        cmp #254                        ; a new line: row, column
        bne :+
        iny
        lda (tp),y
        sta ty_
        iny
        lda (tp),y
        sta tx_
        lda tp
        clc
        adc #3
        sta tp
        bcc @go
        inc tp+1
        bne @go
:       sta tmp
        inc tp
        bne :+
        inc tp+1
:       ldx ty_
        jsr cell
        inc tx_
        lda #0                          ; the letter
        sta src+1
        lda tmp
        asl
        asl
        rol src+1
        asl
        rol src+1
        clc
        adc #<font
        sta src
        lda src+1
        adc #>font
        sta src+1
        ldy #7
:       lda (src),y
        sta (dst),y
        dey
        bpl :-
        rts
cell:   lda #0                          ; bitmap of column tx_ in row X
        sta dst+1
        lda tx_
        asl
        asl
        asl
        clc
        adc tbl,x
        sta dst
        lda tbh,x
        adc #0
        sta dst+1
        rts
; the title: one column of four cells, from the left
title:  lda #TW-1
        sec
        sbc tm
        sta tx_
        asl
        asl
        asl
        clc
        adc #<logo
        sta src
        lda #>logo
        adc #0
        sta src+1
        ldx #1
@c:     jsr cell
        ldy #7
:       lda (src),y
        ora (dst),y
        sta (dst),y
        dey
        bpl :-
        lda src
        clc
        adc #TW*8
        sta src
        bcc :+
        inc src+1
:       inx
        cpx #5
        bne @c
        rts
wipe:   jsr rowadr                      ; row X becomes empty, but the tube's edge and the cat stay
        lda #0
        sta tx_
@c:     ldy tx_
        lda (src),y
        beq @n
        jsr cell
        lda #0
        ldy #7
:       sta (dst),y
        dey
        bpl :-
@n:     inc tx_
        lda tx_
        cmp #TW
        bne @c
        rts
; ---- switched off
off:    ldx #4                          ; the room falls nearly dark
        jsr setpal
        lda #0
        sta lt
        sta lt+1
        sta ps
@v:     jsr frame
        ldx #120
        jsr light1
        ldx ps                          ; the picture collapses from above and below
        jsr dark
        lda #TH-1
        sec
        sbc ps
        tax
        jsr dark
        inc ps
        lda ps
        cmp #6
        bne @v
        lda #0                          ; what is left is one line
        sta tx_
@m:     ldx #6
        jsr cell
        ldy #7
:       lda dash,y
        sta (dst),y
        dey
        bpl :-
        ldx #6
        jsr rowadr
        ldy tx_
        lda #$10
        sta (dst),y
        inc tx_
        lda tx_
        cmp #TW
        bne @m
        lda #0
        sta spron
        sta ps
@h:     jsr frame                       ; and the line shrinks to a dot
        ldx #100
        jsr light1
        ldx #6
        jsr rowadr
        ldy ps
        lda #0
        sta (dst),y
        lda #TW-1
        sec
        sbc ps
        tay
        lda #0
        sta (dst),y
        inc ps
        lda ps
        cmp #TW/2-1
        bne @h
        lda #TW/2-1
        jsr dotc
        lda #TW/2
        jsr dotc
        ldx #30
        jsr sleep
        lda #0
        sta ps
@g:     jsr frame                       ; the dot fades, and all the light with it
        lda ps
        and #15
        bne :+
        lda ps
        lsr
        lsr
        lsr
        lsr
        tay
        lda fade,y
        sta scr+(TY+6)*40+TX+TW/2-1
        sta scr+(TY+6)*40+TX+TW/2
:       inc ps
        lda ps
        cmp #80
        bne @g
        ldx #5
        jsr setpal
        lda #0
        sta lt
        sta lt+1
:       jsr frame
        ldx #64
        jsr light1
        lda lt+1
        cmp #>NLIT
        bne :-
        lda lt
        cmp #<NLIT
        bne :-
        ldx #100
        jsr sleep
; ---- two eyes in the dark
        lda #2
        sta eye
        lda #2
        sta spron
        ldx #4
        jsr sleep
        dec eye
        ldx #4
        jsr sleep
        dec eye
@e:     jsr rnd
        and #127
        ora #64
        tax
        jsr sleep
        ldy #0
:       lda blink,y
        bmi @e
        sta eye
        tya
        pha
        ldx #3
        jsr sleep
        pla
        tay
        iny
        bne :-
blink:  .byte 1,2,2,1,0,255
fade:   .byte $10,$f0,$c0,$b0,0
dash:   .byte 0,0,0,255,255,0,0,0
dotl:   .byte 0,0,1,3,3,1,0,0
dotr:   .byte 0,0,128,192,192,128,0,0
dotc:   sta tx_                         ; half of the dot
        lsr
        ldx #6
        jsr cell
        ldy #7
:       lda tx_
        cmp #TW/2
        lda dotl,y
        bcc @s
        lda dotr,y
@s:     sta (dst),y
        dey
        bpl :-
        rts
dark:   jsr rowadr
        ldy #TW-1
        lda #0
:       sta (dst),y
        dey
        bpl :-
        rts
; ---- once per picture: music and sprites
irq:    pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        jsr mplay
        lda spron
        beq @no
        cmp #2
        beq @eyes
        inc tt                          ; the tail: over and back, with a rest at both ends
        lda tt
        lsr
        lsr
        and #31
        tax
        lda swing,x
        asl
        adc #<((tails & $3fff) / 64)
        sta scr+$3f8
        adc #1
        sta scr+$3f9
        lda #3
        bne @no
@eyes:  lda eye
        clc
        adc #<((eyes & $3fff) / 64)
        sta scr+$3fa
        lda #7
        sta $d029
        lda #4
@no:    sta $d015
        jmp irqout
swing:  .byte 0,0,0,0,1,2,3,4,5,6,7,7,7,7,7,7,6,5,4,3,3,4,5,6,7,6,5,4,3,2,1,0
sprv:   .byte 141+24, 176+50, 165+24, 176+50, 214-12+24, 130-10+50, 0, 0
front:  .incbin "ro_tube.bin"
olo:    .incbin "ro_lo.bin"
ohi:    .incbin "ro_hi.bin"
ov:     .incbin "ro_v.bin"
pal:    .res 16
        .macro LINE r, s
        .byte 254, r, (TW - .strlen(s)) / 2
        .repeat .strlen(s), I
        .byte .strat(s, I) & 63
        .endrepeat
        .endmacro
txl:    .byte <t1, <t2, <t3
txh:    .byte >t1, >t2, >t3
t1:     LINE 6, "A TRACKMO"
        LINE 8, "BY LATENT  2026"
        .byte 255
t2:     LINE 1, "CODE  MUSIC  PICTURES"
        LINE 3, "CLAUDE OPUS 5.6"
        LINE 6, "HARNESS"
        LINE 8, "CLAUDE CODE"
        .byte 255
t3:     LINE 1, "ASKED FOR BY CPLDCPU"
        LINE 4, "THERE WAS NEVER A"
        LINE 6, "PICTURE. ONLY A DOT,"
        LINE 8, "TOO FAST TO SEE."
        .byte 255

