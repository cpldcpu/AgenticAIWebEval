; FLYBACK, part PHOSPHOR: three dots, red, green and blue, light up with the three notes of the music. on: starts it, everything runs in the interrupt while the
; last parts are loaded. Uses $0400 (screen) and $2000-$20FF (the dot)
        .include "res.inc"
        .include "bars.inc"
        .export on
SPR     = $2000
        .zeropage
glow:   .res 8
        .code
on:     sei
        lda #$34
        sta $01
        ldx #0
:       lda dot,x
        sta SPR,x
        lda #32
        sta $0400,x
        sta $0500,x
        sta $0600,x
        sta $06e8,x
        inx
        bne :-
        ldx #7
:       lda ptr,x
        sta $07f8,x
        lda #0
        sta glow,x
        dex
        bpl :-
        ldx #0
:       lda txt,x
        and #$3f
        sta $0400+23*40,x
        inx
        cpx #40
        bne :-
        lda #$35
        sta $01
        ldx #39
        lda #0
:       sta $d800+23*40,x
        dex
        bpl :-
        sta $d020
        sta $d021
        sta $d01b
        sta $d01c
        lda #$ff
        sta $d015
        sta $d017
        sta $d01d
        lda $dd00
        and #$fc
        ora #3
        sta $dd00
        lda ld_bank
        ora #3
        sta ld_bank
        lda #$14
        sta $d018
        lda #$c8
        sta $d016
        lda #$1b
        sta $d011
        lda #<low
        sta $fffe
        lda #>low
        sta $ffff
        lda #251
        sta $d012
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
        rts
; the line below the picture: music, light, the upper dot
low:    pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        lda #<mid
        sta $fffe
        lda #>mid
        sta $ffff
        lda #136
        sta $d012
        ldx #15
:       lda upper,x
        sta $d000,x
        dex
        bpl :-
        lda #0
        sta $d010
        jsr shade
        jsr mplay
        jsr light
        lda row                         ; the text: a word with every note
        and #31
        cmp #12
        bcs @x
        lsr
        lsr
        tax
        ldy words,x
        lda colours,x
        ldx #8
:       sta $d800+23*40,y
        iny
        dex
        bne :-
@x:     jmp irqout
; the two lower dots
mid:    pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        lda #<low
        sta $fffe
        lda #>low
        sta $ffff
        lda #251
        sta $d012
        ldx #15
:       lda lower,x
        sta $d000,x
        dex
        bpl :-
        lda #0
        sta $d010
        lda #1
        jsr shade
        jmp irqout
; colours of the sprites. A = 0: all eight show the red dot, 1: green on 0 to 3, blue on 4 to 7
shade:  bne @two
        ldx glow
        lda red,x
        ldx #7
:       sta $d027,x
        dex
        bpl :-
        rts
@two:   ldx glow+1
        lda green,x
        ldx #3
:       sta $d027,x
        dex
        bpl :-
        ldx glow+2
        lda blue,x
        ldx #3
:       sta $d02b,x
        dex
        bpl :-
        rts
; a dot flares up with its note and goes back to a glimmer
light:  lda fr
        and #7
        bne @hit
        ldx #2
:       lda glow,x
        cmp #3
        bcc :+
        dec glow,x
:       dex
        bpl :--
@hit:   lda tick
        bne @r
        lda row
        and #31
        beq @on
        cmp #4
        beq @on
        cmp #8
        bne @all
@on:    lsr
        lsr
        tax
        lda #9
        sta glow,x
@r:     rts
@all:   lda row+1                       ; the last half bar: all three, brighter and brighter
        cmp #>(R_lines - 16)
        bne @r
        lda row
        cmp #<(R_lines - 16)
        bcc @r
        lda #9
        sta glow
        sta glow+1
        sta glow+2
        rts
red:    .byte 0, 9, 9, 2, 2, 2, 10, 10, 10, 10
green:  .byte 0, 11, 11, 11, 5, 5, 5, 13, 13, 13
blue:   .byte 0, 6, 6, 6, 6, 14, 14, 14, 3, 3
colours:.byte 10, 5, 14
words:  .byte 16, 8, 24
ptr:    .byte SPR/64, SPR/64+1, SPR/64+2, SPR/64+3, SPR/64, SPR/64+1, SPR/64+2, SPR/64+3
CX      = 24 + 160
        .macro DOT mx, my                 ; four sprites around a centre
        .byte <(CX+mx-48), my-42, <(CX+mx), my-42, <(CX+mx-48), my, <(CX+mx), my
        .endmacro
upper:  DOT 0, 94
        DOT 0, 94
lower:  DOT -52, 188
        DOT 52, 188
txt:    .byte "           "
        .byte "GREEN"
        .byte "   "
        .byte "RED"
        .byte "  "
        .byte "BLUE"
        .byte "            "
dot:    .incbin "ph_dot.bin"
