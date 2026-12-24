; RIPTIDE: a twisting tower with a picture on every side. Its lines are ready-made for 32 angles of a quarter turn and the 8 rows of the texture
; (tower.bin at $8000); the program picks one for each of the 40 rows. Brightness is new in every picture, the hues of every other row.
        .include "../core.inc"
ang     = ex                    ; turn of the first row, 8.8
dan     = ex+2                  ; the change from row to row
dda     = ex+4                  ; and the change of that
vp      = ex+6                  ; row of the texture, 8.8
tm      = ex+8
par     = ex+10
turn    = ex+12                 ; the turn of the middle
an      = $30
da      = $32
v       = $34
ls      = $36
ld      = $38
hs      = $3a
hd      = $3c
        .code
        jmp init
        jmp draw
init:   ldx #13
        lda #0
:       sta ex,x
        dex
        bpl :-
        rts
sin:    tay                     ; A: angle -> A signed low, X high (value -127..127)
        ldx #0
        lda sine,y
        bpl :+
        dex
:       rts
draw:   inc tm
        bne :+
        inc tm+1
:       lda turn
        clc
        adc #72                 ; a quarter turn in about 2.3 seconds
        sta turn
        bcc :+
        inc turn+1
:       lda vp
        clc
        adc #36
        sta vp
        bcc :+
        inc vp+1
:       lda tm+1                ; twist: slow, a second slow wave for the bend
        lsr
        lda tm
        ror
        jsr sin
        sta dan
        stx dan+1
        ldy tm+1                ; the first seconds without
        bne :+
        ldy tm
        cpy #150
        bcs :+
        lda #0
        sta dan
        sta dan+1
:       lda tm
        jsr sin
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        ldy tm+1
        cpy #1
        bcs :+
        lda #0
:       sta dda
        ldx #0
        cmp #0
        bpl :+
        dex
:       stx dda+1
        ; the angle of the first row: the middle's less 20 steps
        lda dan
        sta da
        lda dan+1
        sta da+1
        lda dan                 ; * 20 = * 16 + * 4
        asl
        rol da+1
        asl
        rol da+1
        sta da
        ldx da+1
        stx an+1
        asl
        rol an+1
        asl
        rol an+1
        clc
        adc da
        sta da
        lda an+1
        adc da+1
        sta da+1
        lda turn
        sec
        sbc da
        sta an
        lda turn+1
        sbc da+1
        sta an+1
        lda dan
        sta da
        lda dan+1
        sta da+1
        lda vp
        sta v
        lda vp+1
        sta v+1
        lda par
        eor #1
        sta par
        ldx #0
@row:   cpx cut
        bcc :+
        rts
:       lda v+1
        and #15
        tay
        lda an+1
        and #31
        lsr
        ora #$80
        sta ls+1
        ora #$10
        sta hs+1
        lda fold,y              ; the texture's lower half mirrors the upper one
        bcc :+
        ora #$80
:       sta ls
        sta hs
        lda dl,x
        sta ld
        sta hd
        lda dh,x
        sta ld+1
        ldy #15
        .repeat 16
        lda (ls),y
        sta (ld),y
        dey
        .endrepeat
        txa
        and #1
        cmp par
        bne @nh
        lda ld+1
        ora #4
        sta hd+1
        ldy #15
        .repeat 16
        lda (hs),y
        sta (hd),y
        dey
        .endrepeat
@nh:    clc
        lda da
        adc dda
        sta da
        lda da+1
        adc dda+1
        sta da+1
        clc
        lda an
        adc da
        sta an
        lda an+1
        adc da+1
        sta an+1
        lda v
        clc
        adc #187                ; 0.73 rows of the texture per block
        sta v
        lda v+1
        adc #0
        and #15
        sta v+1
        inx
        jmp @row
dl:     .repeat 40,I
        .byte <(MA+12+(I/2)*40)
        .endrepeat
dh:     .repeat 40,I
        .byte >(MA+12+(I/2)*40+(I & 1)*$800)
        .endrepeat
fold:   .repeat 2
        .repeat 8,I
        .byte I*16
        .endrepeat
        .repeat 8,I
        .byte (7-I)*16
        .endrepeat
        .endrepeat
sine:   .incbin "../../gen/sine.bin"
