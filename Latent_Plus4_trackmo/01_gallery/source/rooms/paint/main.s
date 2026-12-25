; A painting: 160 x 200 dots, new colours on every second line. The TED is made to fetch the next of four colour maps by moving the vertical
; scroll register along with the beam; two more colours are written for every pair of lines. The chameleon changes its
; colour: column by column the colours that belong to its skin go some steps round the circle of the TED's hues, their brightness stays.
        .include "room.inc"
        .export hang, take, change
W14     = $0400                 ; working tables, 4 x 25 pairs of lines: map, two colours
W15     = $0480
W16     = $0500
SHUT    = $0580                 ; 0: this pair is dark
MAPS    = $A000
CLOSED  = $C0                   ; the empty map
S15     = $C800
S16     = $C864
BASE    = 22                    ; $FF1E just before the earliest arrival; the interrupt comes in two groups, 20 apart
        .ifndef LEAD
LEAD    = 8                     ; cycles behind the slide: 6 to 11 are right in both plus4emu and VICE
        .endif
        .zeropage
q:      .res 1
cnt:    .res 1
fl:     .res 1                  ; 1: the skin changes
cc:     .res 1                  ; the next column
cw:     .res 1                  ; frames to wait
cs:     .res 1                  ; which way next
cd:     .res 1                  ; slices of the tables still to be made
tx:     .res 1                  ; where the next one begins
km:     .res 1
tmp:    .res 1
        .code
; ---- the picture is in memory: show it, opening from the middle
hang:   ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        tax
:       .repeat 8, I
        sta CLOSED*$100+I*$100,x
        .endrepeat
        inx
        bne :-
        ldx #99
:       lda #CLOSED
        sta W14,x
        lda #0
        sta W15,x
        sta W16,x
        sta SHUT,x
        dex
        bpl :-
        lda #$20
        sta b12
        jsr waitgo
        sei
        SETW $fffe, irq
        lda b12
        ora fh
        sta $ff12
        lda #CLOSED
        sta $ff14
        lda #$14
        sta $ff07
        lda #0
        sta $ff0b
        sta $ff19
        lda #2
        sta $ff0a
        sta $ff09
:       lda $ff1d
        cmp #230
        bcc :-
        lda #$38
        sta $ff06
        cli
@o:     lda #49
        sec
        sbc cnt
        sta q
        jsr openp
        lda #50
        clc
        adc cnt
        sta q
        jsr openp
        ldx #1
        jsr wait
        inc cnt
        lda cnt
        cmp #50
        bne @o
        rts
change: lda #0                  ; starts when the picture has been seen for a while
        sta cs
        sta tx
:       jsr tables
        lda tx
        bne :-
        lda #39
        sta cc
        lda #60
        sta cw
        lda #1
        sta fl
        rts
; every hue some steps on: tables for the left and the right half of a byte, 16 places a call (all at once would take more than a picture)
tables: ldx cs
        lda by,x
        sta tmp
        ldx tx
@l:     txa
        lsr
        lsr
        lsr
        lsr
        jsr turn
        asl
        asl
        asl
        asl
        sta km
        txa
        and #15
        ora km
        sta THI,x
        txa
        and #15
        jsr turn
        sta km
        txa
        and #$f0
        ora km
        sta TLO,x
        inx
        txa
        and #15
        bne @l
        stx tx
        rts
turn:   cmp #2                  ; black and grey stay
        bcc :+
        tay
        lda where,y
        clc
        adc tmp
        cmp #14
        bcc @i
        sbc #14
@i:     tay
        lda ring,y
:       rts
ring:   .byte 2,8,9,7,10,15,5,12,3,13,6,14,4,11
where:  .byte 0,0,0,8,12,6,10,3,1,2,4,13,7,9,11,5
by:     .byte 11,9,8            ; three steps back: fire; from there to the other side: night; home
; in each frame: one column
skin:   lda cw
        beq :+
        dec cw
        rts
:       lda cd                  ; new tables: made while nothing moves
        beq :+
        dec cd
        jsr tables
        lda cd
        bne @z
        lda #24
        sta cw
@z:     rts
:       ldx cc
        .repeat 25,R
        lda MASK+R*40,x
        bne :+
        jmp .ident(.sprintf("s%d", R))
:       sta km
        .repeat 4,M
        .scope
        lda MAPS+M*$800+$400+R*40,x
        asl km
        bcc :+
        tay
        lda THI,y
:       asl km
        bcc :+
        tay
        lda TLO,y
:       sta MAPS+M*$800+$400+R*40,x
        .endscope
        .endrepeat
.ident(.sprintf("s%d", R)):
        .endrepeat
        lda #1
        sta cw
        dec cc
        bpl :+
        lda #39
        sta cc
        lda #16
        sta cd
        ldx cs
        inx
        cpx #3
        bne @s
        ldx #0
@s:     stx cs
:       rts
; ---- dark again, from the edges to the middle, then the screen is off
take:   lda #0
        sta fl
        lda #49
        sta cnt
@c:     lda #49
        sec
        sbc cnt
        sta q
        jsr shutp
        lda #50
        clc
        adc cnt
        sta q
        jsr shutp
        ldx #1
        jsr wait
        dec cnt
        bpl @c
        ldx #2
        jsr wait
        jmp black
; pair q -> place in the tables X, map Y
index:  lda q
        and #3
        tay
        lda q
        lsr
        lsr
        clc
        adc p25,y
        tax
        rts
p25:    .byte 0,25,50,75
maps:   .byte >MAPS,>MAPS+8,>MAPS+16,>MAPS+24
openp:  jsr index
        inc SHUT,x
        lda S15,x
        sta W15,x
        lda S16,x
        sta W16,x
        lda maps,y
        sta W14,x
        rts
shutp:  jsr index
        lda #0
        sta SHUT,x
        sta W15,x
        sta W16,x
        lda #CLOSED
        sta W14,x
        rts
        .segment "PAGED"
irq:    SAVE
        nop
        nop
        bit $00
        lda $ff1d
        cmp #3                  ; line 1, or 2 when an instruction was long
        bcs late
        WASTE 16
        lda $ff1e
        sec
        sbc #BASE
        lsr
        lsr
        cmp #17                 ; far too late (the first one after the screen was off): leave this picture out
        bcs done
        sta skip+1
skip:   bpl skip+2
        .res 14, $c9
        .byte $c5, $ea
        .assert >(skip+2) = >(skip+18), lderror, "the slide crosses a page"
        WASTE LEAD
        jmp lines
late:   inc DBG+6               ; no picture this time
done:   lda #0
        sta $ff15
        sta $ff16
        lda #$38
        sta $ff06
        jsr play
        lda fl
        beq :+
        jsr skin
:       STAMP
        LEAVE
        .segment "FLI"
lines:  ldy #0
        .repeat 100,Q           ; 45 cycles for two lines
        lda W14+(Q .mod 4)*25+Q/4
        sta $ff14
        lda #$38+((2+2*Q) & 7)
        sta $ff06
        WASTE 6
        lda W15+(Q .mod 4)*25+Q/4
        sta $ff15
        lda W16+(Q .mod 4)*25+Q/4
        sta $ff16
        WASTE 9
        .endrepeat
        jmp done
        .segment "SKIN"
MASK:   .incbin "chameleon_skin.bin"
        .segment "BSS"
THI:    .res 256
TLO:    .res 256
