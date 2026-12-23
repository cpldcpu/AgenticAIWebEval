; ---- the scanner: one page (8 pieces of 32 bytes) per call. It reads the real memory and draws two dots of the strip per piece
scan:   lda spage
        .repeat 32, i
        sta so+i*3+2
        .endrepeat
        and #3
        tax
        lda pmask,x
        sta smask
        ldx #0
        ldy #0
sp1:    lda #0
so:     .repeat 32, i
        ora $ff00+i,x
        .endrepeat
        beq empty
        lda smask
        bne sput
empty:  inc cnt
        bne :+
        inc cnt+1
:       lda #0
sput:   sta acc,y
        txa
        clc
        adc #32
        tax
        iny
        cpy #8
        bne sp1
        lda #0
        sta scp+1
        lda spage
        sec
        sbc #8
        and #$fc
        asl
        rol scp+1
        clc
        adc #<(LETTERS+STRIP*8)
        sta scp
        lda scp+1
        adc #>(LETTERS+STRIP*8)
        sta scp+1
        lda smask
        eor #$ff
        sta smask
        ldy #7
:       lda (scp),y
        and smask
        ora acc,y
        sta (scp),y
        dey
        bpl :-
        inc spage
        lda spage
        cmp #$a0
        beq :+
        rts
pmask:  .byte $c0, $30, $0c, $03
