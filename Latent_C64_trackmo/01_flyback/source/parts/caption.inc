; A caption in the lower border: 24 characters of the machine's own font in 8 sprites. CAPSPR: 512 bytes in the VIC's bank, CAPSCR: a screen (only its pointers are used)
; capinit once; captext with A/X = text (24 screen codes); capstep every frame; capcolour sets the sprites' colour
capinit:sei
        lda #$34
        sta $01
        ldx #7
:       txa
        clc
        adc #<((CAPSPR & $3fff) >> 6)
        sta CAPSCR+$3f8,x
        dex
        bpl :-
        lda #0
        tax
:       sta CAPSPR,x
        sta CAPSPR+$100,x
        inx
        bne :-
        lda #$35                        ; the sprites' places never change
        sta $01
        ldx #14
        ldy #7
:       lda #250
        sta $d001,x
        lda capx,y
        sta $d000,x
        dex
        dex
        dey
        bpl :-
        lda #$80
        sta $d010
        lda #0
        sta $d01b
        sta $d01c
        sta $d01d
        sta $d017
        sta capcol
        sta capn
        lda #$34
        sta $01
        cli
        rts
captext:sta @t+1
        stx @t+2
        lda #<CAPSPR
        sta p2
        lda #>CAPSPR
        sta p2+1
        ldx #0
@c:     stx @x+1
@t:     lda $ffff,x
        sta p1
        lda #0
        asl p1
        rol
        asl p1
        rol
        asl p1
        rol
        ora #$d0                        ; code * 8 + $D000
        sta p1+1
        sei
        lda #$33                        ; the character ROM
        sta $01
        ldy #7
:       lda (p1),y
        sta capbuf,y
        dey
        bpl :-
        lda #$34
        sta $01
        cli
        ldy #18                         ; into rows 6 to 13 of the sprite
        ldx #0
:       lda capbuf,x
        sta (p2),y
        iny
        iny
        iny
        inx
        cpx #8
        bne :-
@x:     ldx #0
        inx
        inc p2                          ; next column; after three of them the next sprite
        lda p2
        and #$3f
        cmp #3
        bne :+
        lda p2
        clc
        adc #61
        sta p2
        bcc :+
        inc p2+1
:       cpx #24
        bne @c
        lda #1
        sta capn
        lda #0
        sta capt
        rts
capbuf: .res 8
capramp:.byte 0,0,11,11,12,12,15,15,1,1,1,15,15
capstep:lda capn                        ; fades in, stays, fades out: 200 frames
        beq @off
        inc capt
        ldx capt
        cpx #150
        bcs @fade
        cpx #48
        bcc :+
        ldx #48
:       txa
        lsr
        lsr
        tax
        lda capramp,x
        sta capcol
        rts
@fade:  txa
        sbc #150
        lsr
        lsr
        cmp #9
        bcs @end
        eor #$ff
        adc #9
        tax
        lda capramp,x
        sta capcol
        rts
@end:   lda #0
        sta capn
@off:   lda #0
        sta capcol
        rts
; the sprites, with colour A; none if it is black
capcolour:
        tax
        beq :+
        ldy #$ff
        sty $d015
:       sta $d027
        sta $d028
        sta $d029
        sta $d02a
        sta $d02b
        sta $d02c
        sta $d02d
        sta $d02e
        rts
capx:   .repeat 8, I
        .byte <(24 + 64 + I * 24)
        .endrepeat
