; SLIVER: the show. 80 frames per bar; while a part runs, the next one is unpacked into the other buffer.
        .include "core.inc"
        .export script
        .import vecstart, vecframe
        .import e_title, e_sheet, e_cube, e_morph, e_board, e_gem, e_rings, e_glass, e_ribbon, e_star, e_let0, e_let1, e_let2, e_let3, e_let4, e_let5, e_logo, e_last
        .importzp obj, vdone, c3, c3r
        .zeropage
tn:     .res 1
tw:     .res 2
        .segment "CODE2"
.macro PART buf
        lda #>(buf)
        jsr begin
.endmacro
.macro NEXT4 packed, buf, bar, beat     ; the letters: unpack, wait, begin
        DEPACK packed
        AT bar, beat
        EFFECT nothing
        jsr clear
        PART buf
.endmacro
.macro SCENE text, glow
        jsr off
        jsr clear
        TEXT text
        BANDS glow
.endmacro
begin:  pha
        EFFECT nothing
        pla
        sta obj+1
        lda #0
        sta obj
        jsr vecstart
        EFFECT vecframe
        rts
off:    EFFECT nothing                  ; everything black
        BANDS b_dark
        lda #0
        sta $ff16
        sta $ff17
paint:  sta c3                          ; the third colour, in one go
        ldx #0
:       .repeat 3,I
        sta COLOUR+I*$100,x
        .endrepeat
        inx
        bne :-
:       sta COLOUR+$300-256+0,x
        inx
        cpx #32
        bne :-
        rts

script: lda #20
        sta c3r
        jsr off
        DEPACK e_title
        DEPACK e_sheet
        AT 2,0
        TEXT t_2
        PART BUFA
        DEPACK e_cube
        AT 9,3
        SCENE t_4, b_cube
        AT 10,0
        PART BUFB
        DEPACK e_morph
        AT 14,0
        TEXT t_5
        AT 18,0
        SCENE t_6, b_morph
        PART BUFA
        DEPACK e_board
        AT 26,0
        SCENE t_3, b_board
        PART BUFB
        DEPACK e_gem
        AT 34,0
        SCENE t_7, b_gem
        PART BUFA
        DEPACK e_glass
        AT 42,0
        SCENE t_8, b_dark
        lda #$36
        sta $ff16
        DEPACK e_rings
        PART BUFB
        DEPACK e_ribbon
        AT 49,3
        SCENE t_16, b_ribbon
        AT 50,0
        PART BUFA
        DEPACK e_star
        AT 58,0
        SCENE t_9, b_star
        PART BUFB
        DEPACK e_let0
        AT 66,0
        SCENE t_0, b_let
        PART BUFA
        NEXT4 e_let1, BUFB, 68,0
        NEXT4 e_let2, BUFA, 70,0
        NEXT4 e_let3, BUFB, 72,0
        NEXT4 e_let4, BUFA, 74,0
        NEXT4 e_let5, BUFB, 76,0
        DEPACK e_last
        AT 78,0
        SCENE t_0, b_dark
        lda #$26
        sta $ff16
        lda #$46
        sta $ff17
        lda #$7b
        jsr paint
        DEPACK e_logo
        PART BUFA
        ldx #0                  ; texts, two bars each; the last part starts again whenever it has ended
        stx tn
@t:     ldx tn
        lda t_l,x
        ldy t_h,x
        pha
        tya
        tax
        pla
        jsr textout
        lda fr
        clc
        adc #160
        sta tw
        lda fr+1
        adc #0
        sta tw+1
@l:     lda vdone
        beq :+
        PART BUFA
:       lda fr
        cmp tw
        lda fr+1
        sbc tw+1
        bcc @l
        inc tn
        lda tn
        cmp #NT
        bne @t
        lda #0
        sta tn
        beq @t
NT      = 9
t_l:    .lobytes t_0,t_11,t_19,t_12,t_13,t_14,t_15,t_17,t_18
t_h:    .hibytes t_0,t_11,t_19,t_12,t_13,t_14,t_15,t_17,t_18

; bands: colour above, the one that flashes; line, colour; ... Lines n with n and 7 = 0, 2 or 6: there the write is out of sight
; Every table needs a line 66 and a line 130: the character sets change there. At most 15 lines.
b_dark: .byte 0,$80, 66,0, 130,0, 0
.macro GLOW h
        .byte 0,3, 58,h, 66,$10+h, 74,$20+h, 82,$30+h, 90,0, 98,h, 106,$10+h, 114,h, 130,0, 0
.endmacro
b_cube: GLOW $04
b_morph: .byte 0,2, 34,$06, 42,$16, 50,$26, 58,0, 66,$16, 74,$06, 82,0, 98,$06, 106,0, 122,$06, 130,0, 0                              ; from above, thinner and thinner
b_board: .byte 0,0, 18,$22, 26,0, 34,$02, 58,$12, 66,$12, 82,$22, 90,$12, 114,$02, 130,$02, 138,0, 146,$22, 154,0, 0                                   ; wide, between two lines
b_gem:  .byte 0,6, 34,$0b, 42,0, 58,$0b, 66,0, 74,$1b, 82,0, 90,$2b, 98,$1b, 114,$0b, 130,$0b, 138,0, 0                                        ; closer and closer towards the ground
b_ribbon: .byte 0,5, 26,$05, 34,0, 42,$15, 50,0, 66,0, 74,$05, 82,$25, 90,$05, 114,0, 122,$15, 130,0, 138,$05, 146,0, 0                     ; the same above and below
b_star: .byte 0,1, 42,$03, 50,$33, 58,$03, 66,0, 98,$03, 106,$23, 114,$03, 122,0, 130,0, 0                                                   ; two beams
b_let:  .byte 0,4, 26,$01, 50,$11, 58,$01, 66,0, 74,$31, 82,0, 90,$01, 98,$11, 122,$01, 130,$01, 146,0, 0
.macro T colour, text
        .local from, to
        .byte colour, to-from
from:   .byte text
to:
.endmacro
        .include "charmap.inc"
t_0:    .byte 0,0
t_2:    T $31, "A SHEET OF LIGHT"
t_3:    T $32, "THREE STRIPS, WOVEN"
t_4:    T $31, "NOTHING IS DRAWN TWICE"
t_5:    T $31, "ONLY THE SLIVERS THAT CHANGE"
t_6:    T $32, "EIGHT CORNERS, ANY SHAPE"
t_7:    T $35, "TWELVE FACES"
t_8:    T $36, "LOOK THROUGH IT"
t_9:    T $34, "TWO SOLIDS IN ONE PLACE"
t_10:   .byte 0,0
t_11:   T $41, "CODE, SHAPES AND MUSIC: CLAUDE"
t_19:   T $41, "PICTURE: GPT IMAGE"
t_12:   T $41, "PACKED WITH EXOMIZER"
t_13:   T $41, "BUILT WITH CC65 AND PLUS4EMU"
t_14:   T $41, "A LONGER BORDER, A FASTER CPU"
t_15:   T $41, "GREETINGS TO EVERYBODY WITH A TED"
t_17:   T $41, "SLIVER BY LATENT, 2026"
t_18:   .byte 0,0
t_16:   T $32, "FOLDED"
