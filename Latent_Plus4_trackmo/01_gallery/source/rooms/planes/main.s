; Planes: SLIVER's engine: between two pictures only the slivers between the old and the new place of every edge are flipped. Even lines in one
; frame, odd lines in the next. It hangs over a shelf of light that answers the music.
        .include "room.inc"
        .include "planes.inc"
        .export enter
        .import vecinit, vecstart, vecframe, vdone
        .importzp obj, c3, c3r
        .include "border.inc"
        .zeropage
q:      .res 2
        .code
bcol0:  .byte 0
blin:   .byte 66,122,130,138,146,154,LASTL
bcol:   .byte 0,$06,$16,$26,$06,0,0
bset:   .byte >CH+8,>CH+8,>CH+16,>CH+16,>CH+16,>CH+16,>CH+16,>CH+16
picend: lda #>CH
        sta $ff13
        lda mrow                ; the shelf
        and #7
        tax
        lda beat,x
        sta bcol+3
        sec
        sbc #$10
        sta bcol+2
        rts
beat:   .byte $56,$46,$36,$26,$26,$26,$26,$26
effect: jmp vecframe
enter:  ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        tax
@c:     lda #0
        .repeat 24,I
        sta CH+I*$100,x
        .endrepeat
        .repeat 4,I
        sta COLOUR+I*$100,x
        .endrepeat
        lda #4                  ; rows 0-19: columns 4-35: column * 8 + (row & 7); the rest: column 0, row 4 of the band
        .repeat 4,I
        sta SCREEN+I*$100,x
        .endrepeat
        inx
        beq :+
        jmp @c
:       SETW q, SCREEN
@r:     txa
        and #7
        ldy #4
        clc
:       sta (q),y
        adc #8
        iny
        cpy #36
        bne :-
        lda q
        clc
        adc #40
        sta q
        bcc :+
        inc q+1
:       inx
        cpx #20
        bne @r
        lda #20
        sta c3r
        jsr vecinit
        lda #<OBJ
        sta obj
        lda #>OBJ
        sta obj+1
        jsr vecstart
        jsr waitgo
        BORDER_ON $98, >CH, >COLOUR
:       lda mbar
        cmp #E_FILL
        bcc :-
        jmp black
        .segment "OBJ"
OBJ:    .incbin "planes.bin"
