; ---- one line of 24 letters in eight sprites below the picture. Everything happens in the interrupt
        .segment "MORE"
texts:  lda twant
        cmp tnow
        beq tup
        lda bright              ; another one: first the old one goes dark
        beq tnew
        dec bright
        beq :+
        dec bright
:        jmp tcol8
tup:    cmp #$ff
        beq tret
        lda bright
        cmp #14
        bcs tret
        inc bright
        inc bright
tcol8:  ldx bright
        lda TFADE,x
        ldx #7
:       sta $d027,x
        dex
        bpl :-
tret:   rts
tnew:   lda twant
        cmp #$ff
        bne :+
        sta tnow
        rts
:       lda #6                  ; six letters per frame
        sta tlen+1
tn1:    jsr letter
        inc tcolu
        lda tcolu
        cmp #24
        bcs :+
        dec tlen+1
        bne tn1
        rts
:       lda #0
        sta tcolu
        lda twant
        sta tnow
        rts
letter: lda twant               ; texts are 24 letters long: address = 24 * n
        asl
        asl
        asl
        sta tx
        lda #0
        sta tx+1
        lda tx
        asl
        rol tx+1
        clc
        adc tx
        bcc :+
        inc tx+1
:       clc
        adc #<TEXTS
        sta tx
        lda tx+1
        adc #>TEXTS
        sta tx+1
        ldy tcolu
        lda (tx),y
        ldy #0                  ; its picture in the character ROM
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
        lda tcolu               ; sprite = col / 3, byte in the row = col mod 3
        ldx #$ff
        sec
:       sbc #3
        inx
        bcs :-
        adc #3
        sta tfirst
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
        adc tfirst
        tax
        lda #$31                ; character ROM without the KERNAL; no other interrupt can come now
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
        lda #$35
        sta $01
        rts
TFADE:  .byte 0,0,11,11,11,11,12,12,12,12,15,15,15,15,1,1
