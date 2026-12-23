        .segment "MORE"
; ---- everything is multiplied by nothing: fading is a new table of shades
shades: ldx #0
:       lda SHADE,x
        ldy oval
        beq :+
        cmp #3                  ; the empty oval: everything that is not background has the same shade
        lda #0
        bcc :+
        lda #4
:       sec
        sbc dark
        bcs :+
        lda #0
:       sta SL,x
        asl
        asl
        asl
        asl
        sta SH,x
        inx
        bne :---
        ldx #48
        jmp draw
fadein: lda #15
:       sta dark
        jsr shades
        dec dark
        lda dark
        bpl :-
        inc dark
        rts
ovalin: lda #4
:       sta dark
        jsr shades
        lda #12
        jsr wait
        dec dark
        lda dark
        bpl :-
        inc dark
        rts
fadeout:lda #0
:       sta dark
        jsr shades
        inc dark
        lda dark
        cmp #16
        bne :-
        rts

; ---- joystick: direction A/X, Y = 0 forward, $ff backward
push:   sta p
        stx p+1
        sty t
        ldy #31
:       lda (p),y
        eor t
        sec
        bit t
        bmi :+
        clc
:       adc zcur,y
        bvc :+
        lda #127                ; not further than the edge
        ldx zcur,y
        bpl :+
        lda #$81
:       sta zcur,y
        dey
        bpl :---
        rts
random: lda rnd
        asl
        rol rnd+1
        bcc :+
        eor #$2d
:       eor frame
        sta rnd
        rts
; somebody else: three different people of the story are mixed, and a little chance is added
stranger:
        ldx #31
:       lda #0
        sta zcur,x
        dex
        bpl :-
        sta smiles
        sta males
        lda #3
        sta i
sthree: jsr random
        and #$20                ; the next one is 1 or 2 places further on, so nobody comes twice
        clc
        adc #$20
        adc who
        and #$e0
        sta who
        tay
        ldx #0
:       lda faces,y
        cmp #$80
        ror                     ; 1/2 + 1/16
        sta t
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        clc
        adc t
        clc
        adc zcur,x
        bvc :++
        lda zcur,x              ; not further than the edge
        bmi :+
        lda #127
        .byte $2c
:       lda #$81
:       sta zcur,x
        iny
        inx
        cpx #32
        bne :---
        dec i
        bne sthree
        ldx #31
:       jsr random
        and #15
        sec
        sbc #8
        clc
        adc zcur,x
        bvs :+
        sta zcur,x
:       dex
        bpl :--
        rts
; may the joystick go further in this direction? X = 0 smile, 1 female/male; Y = 0 up, $ff down. Carry: no
limit:  lda smiles,x
        cpy #0
        bne :+
        cmp #4
        beq lno
        inc smiles,x
        clc
        rts
:       cmp #$fc
        beq lno
        dec smiles,x
        clc
        rts
lno:    sec
        rts
