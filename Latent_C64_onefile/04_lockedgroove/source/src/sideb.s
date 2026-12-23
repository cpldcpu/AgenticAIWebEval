; Side B: the runners. Ten angles are stored; the other ten are the same figures turned by 180 degrees.
        .export sideb_copy, xturn
        .import jobs                    ; texts and numbers go on meanwhile
        .import sideb, sidedst, runpose, posetab, posecol
        .zeropage
src:    .res 2
dst:    .res 2
ang:    .res 1
pose:   .res 1
cnt:    .res 1
        .code
sideb_copy:
        lda #<sideb
        sta src
        lda #>sideb
        sta src+1
        lda #0
        sta ang
aloop:  lda #0
        sta pose
ploop:  lda ang
        asl
        asl
        tax
        lda sidedst,x
        ldy #$60                ; upper bank
        jsr straight
        lda ang
        asl
        asl
        tax
        lda sidedst+1,x
        ldy #$e0
        jsr straight
        lda ang
        asl
        asl
        tax
        lda sidedst+2,x
        ldy #$60
        jsr turned
        lda ang
        asl
        asl
        tax
        lda sidedst+3,x
        ldy #$e0
        jsr turned
        lda src
        clc
        adc #63
        sta src
        bcc :+
        inc src+1
:       jsr jobs
        inc pose
        lda pose
        cmp #10
        bne ploop
        inc ang
        lda ang
        cmp #10
        bne aloop
        ldx #19
:       lda runpose,x
        sta posetab,x
        dex
        bpl :-
        lda #1
        ldx #10
:       sta posecol,x
        dex
        bpl :-
        rts

; slot a (angle), page y -> dst = y * 256 + (a * 11 + pose) * 64; carry set: this bank does not have the angle
target: cmp #255
        beq :+
        sty dst+1
        sta cnt
        asl
        asl
        clc
        adc cnt
        asl
        adc cnt                 ; * 11
        adc pose
        sta cnt
        lsr
        lsr
        clc
        adc dst+1
        sta dst+1
        lda cnt
        lsr
        ror
        ror
        and #$c0
        sta dst
        clc
        rts
:       sec
        rts
straight:
        jsr target
        bcs :++
        ldy #62
:       lda (src),y
        sta (dst),y
        dey
        bpl :-
:
nowhere: rts
; backwards, with the bits of every byte reversed; the picture then sits three dots further right
turned: jsr target
        bcs nowhere
        ldy #62
tloop:  lda (src),y
        tax
        sty cnt
        lda #62
        sec
        sbc cnt
        tay
        lda revtab,x
        sta (dst),y
        ldy cnt
        dey
        bpl tloop
        lda #3
        sta xturn
        rts
        .data
xturn:  .byte 0                 ; how far the turned figures (angles 10-19) have to be moved left
        .segment "TABLES"
revtab: .repeat 256, B
        .byte ((B&1)<<7)|((B&2)<<5)|((B&4)<<3)|((B&8)<<1)|((B&16)>>1)|((B&32)>>3)|((B&64)>>5)|((B&128)>>7)
        .endrepeat
