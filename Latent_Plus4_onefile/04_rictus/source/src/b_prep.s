; RICTUS: which line of the picture each line of the window shows, and when new colours are due. 36 cycles per line: Y counts the lines, X looks up
        .include "core.inc"
        .import t1, t2, STAY, rn1, rn2, SUBT, CELL, SUBD, PHL, PHB
        .importzp rg
        .export ptw, prep, patchon, patchoff
        .include "../gen/data.inc"
        .export b_hi, b_mid, b_msk, x_hi, x_msk, a_lo, a_hi, sk_lo, sk_hi, sr_lo, sr_hi, s_from, s_end
        .segment "PREP"
        .align 256
e0:     jsr event
        jmp b0
e1:     jsr event
        jmp b1
e2:     jsr event
        jmp b2
e3:     jsr event
        jmp b3
loop:   .repeat 8,I
        .ident(.sprintf("l%d",I)):
        .if (I .mod 2) = 0
        lda (px),y
        sta X07+O,y
        sta X07+O+1,y
        .endif
        lda (pa),y
        adc (pb),y              ; carry: always set here
        adc pan                 ; and never here
        tax
        lda CELL,x
        cmp cur
        bne .ident(.sprintf("e%d",I))
        lda SUBT,x
        .ident(.sprintf("b%d",I)):
        sta SUB+O,y
        iny
        .if (I .mod 4) = 3
        lda $ff1d               ; the sample for this raster line
        lsr
        tax
        .ident(.sprintf("sa%d",I/4)): lda $0100,x
        .ident(.sprintf("sz%d",I/4)): sta a:$0011
        .if I < 7
        sec
        .endif
        .endif
        .endrepeat
        cpy #N
        bcs :+
        sec
        jmp loop
:       rts
e4:     jsr event
        jmp b4
e5:     jsr event
        jmp b5
e6:     jsr event
        jmp b6
e7:     cpy #N-1                ; no new colours in the last line
        beq :+
        jsr event
        jmp b7
:       lda #7
        sec
        jmp b7
prep:   lda sp
        sta sa0+1
        sta sa1+1
        lda sp+1
        sta sa0+2
        sta sa1+2
        ldy #0
        lda pan                 ; the lines above the picture
        bpl pos
neg:    lda (pa),y
        clc
        adc (pb),y
        sec
        adc pan
        bcc :+
        cmp #20
        bcs found
:       lda #0
        sta SUB+O,y
        iny
        cpy #N
        bne neg
        lda #1                  ; no picture at all; row 1 is black (row 0 is the column's)
        sta sr
        rts
pos:    lda (pa),y
        clc
        adc (pb),y
        sec
        adc pan
        cmp #20
        bcs found
        lda #0
        sta SUB+O,y
        iny
        cpy #N
        bne pos
        lda #1
        sta sr
        rts
found:  sec
        sbc #28
        bcs :+
        lda #0
:       clc
        adc #8
        lsr
        lsr
        lsr
        cmp #6                  ; the row to begin with
        bcc :+
        lda #6
:       sta sr
        asl
        sta cur
        tya
        and #7
        tax
        lda LLO,x
        sta jv+1
        clc
        tya
        adc #2
        sta lim
        sec
jv:     jmp loop
LLO:    .byte <l0,<l1,<l2,<l3,<l4,<l5,<l6,<l7
        .assert >l0 = >l7, error, "page"
; line Y shows place X of the picture, which lies in half row A, not in the one on show
event:  cpy lim
        bcc late
        inc cur
        cmp cur
        bne far
        lsr
        bcs half
row:    lda #7
        sta SUB+O-1,y           ; VICE goes on to the next row only with a 7 here
        lda #$46
        bne go
half:   stx tm                  ; while colours come in the counter must not be 6 (real TED) or 7 (VICE)
        ldx SUB+O-1,y
        lda STAY,x
        sta SUB+O-1,y
        ldx tm
        lda #$4a
go:     sta E14+O-2,y
        lda SUB+O-2,y
        ora #$80
        sta SUB+O-2,y
        tya
        clc
        adc #3
        sta lim
        lda SUBD,x
        sec
        rts
far:    dec cur
        bcc late                ; upwards: no
        sta tm
        lda cur                 ; the next row, or its lower half if the one wanted is further away
        lsr
        clc
        adc #1
        asl
        cmp tm
        beq :+
        ora #1
:       sta cur
        lda #7
        sta SUB+O-1,y
        lda cur
        lsr
        lda #$46
        bcc go
        lda #$4e
        bne go
late:   eor cur                 ; too early for the next colours: the last line of the row
        and #$fe
        sec
        beq :+
        lda #7
        rts
:       lda SUBT,x
        rts
patchon: lda #$ff
        .byte $2c
patchoff: lda #$00
        sta t1+2
        sta t2+2
        sta sz0+2
        sta sz1+2
        sta wz+2
        rts
; the column: which of the 40 lines
ptw:    inc rg                  ; the stripes run
        bne :+
        lda #160
        sta rg
:       lda sp
        sta wa+1
        lda sp+1
        sta wa+2
        lda rg                  ; its stripes
        sta rn1+1
        sta rn2+1
        ldy #0
        sty sr
        clc
pwl:    .repeat 4,I
        .if (I .mod 2) = 0
        lda (px),y
        sta X07+O,y
        sta X07+O+1,y
        .endif
        lda (pa),y
        adc (pb),y
        clc
        adc pan
        tax
        lda PHL,x
        sta SUB+O,y
        lda PHB,x
        sta E14+O,y
        iny
        clc
        .endrepeat
        lda $ff1d
        lsr
        tax
wa:     lda $0100,x
wz:     sta a:$0011
        clc
        cpy #N
        bcc pwl
        lda E14+O               ; the first line's bitmap goes in with the player's bits
        sta $08
        rts
        .segment "DATA"
        .assert * = DATA, lderror, "data"
        .incbin "../gen/data.bin"
