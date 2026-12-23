; Question and answer: two lines of 24 letters in eight sprites, in the opened lower border. The letters are the machine's own
        .segment "MORE"
ask:    lda #0
        sta qpend
        lda sidx
        asl
        ldy #0
        jsr say
        lda #15
        sta tgoal
        rts
answer: lda sidx
        sec
        rol
        ldy #1
        jsr say
        lda #15
        sta tgoal+1
        rts
quiet:  lda #0
        sta tgoal
        sta tgoal+1
        rts

; text A in line Y
say:    sty line
        tax
        lda #<talk
        sta p
        lda #>talk
        sta p+1
find:   ldy #0
        lda (p),y
        cpx #0
        beq found
        dex
        sec                     ; its length and one more
        adc p
        sta p
        bcc find
        inc p+1
        bne find
found:  sta len
        lda #24
        sec
        sbc len
        lsr
        sta first
        lda #0
        sta col
letter: lda col
        sec
        sbc first
        tay
        lda #32
        bcc :+
        cpy len
        bcs :+
        iny
        lda (p),y
:       ldy #0                  ; its picture in the character ROM
        sty cr+1
        asl
        asl
        rol cr+1
        asl
        rol cr+1
        sta cr
        lda cr+1
        ora #$d0
        sta cr+1
        lda col                 ; sprite = col / 3, byte in the row = col mod 3
        ldx #$ff
        sec
:       sbc #3
        inx
        bcs :-
        adc #3
        ldy line
        beq :+
        adc #30                 ; (carry is set by the addition before)
        sec
        sbc #1
:       sta t
        txa
        lsr
        lsr
        php
        clc
        adc #>SPR
        sta ld+2
        plp
        txa
        and #3
        lsr
        ror
        ror
        clc
        adc t
        tax
        lda $01
        pha
        lda #$31                ; character ROM without the KERNAL: the interrupt needs the RAM up there
        sta $01
        ldy #0
:       lda (cr),y
ld:     sta SPR,x
        inx
        inx
        inx
        iny
        cpy #8
        bne :-
        pla
        sta $01
        inc col
        lda col
        cmp #24
        bne letter
        rts
