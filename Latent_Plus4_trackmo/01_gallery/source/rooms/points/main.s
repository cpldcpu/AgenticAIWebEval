; Points: Saturn, made of circles of points. A circle looks the same after the way from one point to the next, so it has only 8 states; all
; places are ready in tables. In each picture only the circles move that have come a step further, in the bitmap on show: out here, in there.
        .include "room.inc"
        .export enter
BMA     = $4000
        .zeropage
p:      .res 2
k:      .res 1
nr:     .res 1                  ; circles that shall be seen
t:      .res 1
rn:     .res 1                  ; the next one to look at
cn:     .res 1
xf:     .res 24                 ; fraction of a step
xs:     .res 24                 ; step
du:     .res 24                 ; steps to go
        .segment "TAB"
TL:     .incbin "points_L.bin"
TH:     .incbin "points_H.bin"
TM:     .incbin "points_M.bin"
        .include "points_code.inc"
        .segment "COL"
        .incbin "points_col.bin"
        .code
irq:    SAVE
        lda $ff1d
        cmp #206
        bcc :+
        inc DBG+6
        sta DBG+7
:       jsr play
        inc t
        ldx #NR-1
@s:     clc
        lda xf,x
        adc spd,x
        sta xf,x
        bcc :+
        inc du,x
:       dex
        bpl @s
        lda #NR
        sta cn
@l:     ldx rn
        lda st,x                ; on show? 0: no, 1: yes, 2: shall go
        beq @new
        lda du,x
        beq @n
        jsr time
        bcs @end                ; it is the first one in the next picture
        dec du,x
        jsr move
        jmp @n
@new:   lda #0
        sta du,x
        cpx nr
        bcs @n
        jsr time
        bcs @end
        inc st,x
        jsr show
@n:     ldx rn
        inx
        cpx #NR
        bcc :+
        ldx #0
:       stx rn
        dec cn
        bne @l
@end:   STAMP
        LEAVE
; is there time for circle X before the next interrupt? carry: no
time:   lda $ff1c
        lsr
        bcs :+
        lda $ff1d
        cmp #204
        bcs :+
        cmp lim,x
        rts
:       clc
        rts
; circle X: from its step to the next one
move:   jsr from
        inc xs,x
        jsr into
        jmp mv
show:   jsr into
        jmp dw
from:   lda xs,x                ; old list
        and #7
        sta k
        txa
        asl
        asl
        asl
        ora k
        tay
        lda ll,y
        sta a1+1
        lda lh,y
        sta a1+2
        lda ll,y
        clc
        adc #<TSIZE
        sta b1+1
        lda lh,y
        adc #>TSIZE
        sta b1+2
        lda b1+1
        clc
        adc #<TSIZE
        sta c1+1
        lda b1+2
        adc #>TSIZE
        sta c1+2
        rts
into:   lda xs,x                ; new list
        and #7
        sta k
        txa
        asl
        asl
        asl
        ora k
        tay
        lda ll,y
        sta a2+1
        sta a3+1
        lda lh,y
        sta a2+2
        sta a3+2
        lda ll,y
        clc
        adc #<TSIZE
        sta b2+1
        sta b3+1
        lda lh,y
        adc #>TSIZE
        sta b2+2
        sta b3+2
        lda b2+1
        clc
        adc #<TSIZE
        sta c2+1
        sta c3+1
        lda b2+2
        adc #>TSIZE
        sta c2+2
        sta c3+2
        lda num,x
        tax
        ldy #0
        rts
mv:
a1:     lda $ffff,x
        sta p
b1:     lda $ffff,x
        sta p+1
c1:     lda $ffff,x
        eor (p),y
        sta (p),y
a2:     lda $ffff,x
        sta p
b2:     lda $ffff,x
        sta p+1
c2:     lda $ffff,x
        eor (p),y
        sta (p),y
        dex
        bpl mv
        rts
dw:
a3:     lda $ffff,x
        sta p
b3:     lda $ffff,x
        sta p+1
c3:     lda $ffff,x
        eor (p),y
        sta (p),y
        dex
        bpl dw
        rts
st:     .res 32
enter:  ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        sta p
        lda #>BMA
        sta p+1
        ldy #0
        tya
        ldx #$20
:       sta (p),y
        iny
        bne :-
        inc p+1
        dex
        bne :-
        lda #BMA/$400
        sta b12
        jsr waitgo
        sei
        SETW $fffe, irq
        lda #204
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        lda #$18
        sta $ff14
        lda b12
        ora fh
        sta $ff12
        lda #$08
        sta $ff07
        lda #0
        sta $ff19
        sta $ff15
        lda #$3b
        sta $ff06
        cli
@o:     lda nr                  ; circle after circle
        cmp #NR
        bcs :+
        inc nr
        ldx #6
        jsr wait
        jmp @o
:       lda #E_DOTS-1
:       cmp mbar
        bne :-
        lda #9
:       cmp mrow
        bne :-
        ldx #0                  ; the light goes out, cell by cell
@q:     ldy #0
:       lda #0
        sta $1c00,x
        sta $1d00,x
        sta $1e00,x
        sta $1f00,x
        sta $1800,x
        sta $1900,x
        sta $1a00,x
        sta $1b00,x
        txa
        clc
        adc #77
        tax
        iny
        cpy #8
        bne :-
        cpx #0
        beq :+
        txa
        pha
        ldx #1
        jsr wait
        pla
        tax
        jmp @q
:       lda #E_DOTS
:       cmp mbar
        bne :-
        jmp black
