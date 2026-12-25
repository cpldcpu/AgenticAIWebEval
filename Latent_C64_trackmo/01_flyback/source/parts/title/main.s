; FLYBACK, part TITLE: the white of the beam stays, letters made of raster lines appear in it and shake until they find their rhythm. Then the light goes down.
; on: starts it, everything runs in the interrupt, so the next part can be loaded. off: leaves a black screen
        .include "res.inc"
        .include "bars.inc"
        .export on, off
TOP     = 8                             ; first row of the letters
FIRST   = 50 + TOP*8
        .zeropage
age:    .res 2                          ; frames
amp:    .res 1
ln:     .res 1
        .segment "SCREEN"
screen: .res 40*TOP, 0
        .incbin "ti_scr.bin"
        .res 40*(25-TOP-9), 0
        .res 24, 0
        .segment "CHARS"
chars:  .incbin "ti_ch.bin"
        .res chars + 248*8 - *           ; the letters of the small line go to the end
        .code
on:     sei
        lda #$31                        ; the letters of the small line come from the machine
        sta $01
        ldx #0
:       lda $d000,x
        sta chars+220*8,x
        inx
        cpx #27*8
        bne :-
        ldx #7
        lda #0
:       sta chars+220*8,x
        dex
        bpl :-
        lda #$35
        sta $01
        ldx #0
        txa
        sta age
        sta age+1
        lda #1                          ; everything is white
:       sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        inx
        bne :-
        ldx #39
:       lda small,x
        sta screen+20*40,x
        dex
        bpl :-
        lda #1
        sta $d020
        sta $d021
        lda #$02+$40                    ; bank 1: the loader's lines stay as they are
        lda $dd00
        and #$fc
        ora #2
        sta $dd00
        lda ld_bank
        and #$fc
        ora #2
        sta ld_bank
        lda #<((screen & $3c00) >> 6 | (chars & $3800) >> 10)
        sta $d018
        lda #$cb
        sta $d016
        lda #0
        sta $d015
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #FIRST-3
        sta $d012
        lda #$1b
        sta $d011
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
        rts
off:    jmp black
irq:    pha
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
        lda amp
        clc
        adc #>wob
        sta w+2
        lda fr
        asl
        tay
        ldx #72
loop:   lda $d012
:       cmp $d012
        beq :-
w:      lda wob,y
        sta $d016
        iny
        dex
        bne loop
        lda #$cb
        sta $d016
        jsr mplay
        jsr step
        jmp irqout
; ---- what happens when
step:   inc age
        bne :+
        inc age+1
:       lda age+1
        bne @late
        lda age                         ; the letters appear row by row, blue on white
        lsr
        lsr
        cmp #9
        bcs @small
        tax
        lda rowl,x
        sta @c+1
        lda rowh,x
        sta @c+2
        ldx #39
        lda #6
@c:     sta $d800,x
        dex
        bpl @c
        lda #3
        sta amp
        rts
@small: lda age                         ; the shaking gets weaker
        ldx #3
        cmp #90
        bcc :+
        dex
        cmp #140
        bcc :+
        dex
        cmp #180
        bcc :+
        dex
:       stx amp
        cmp #200
        bcc @r
        sbc #200
        lsr
        cmp #28
        bcs @r
        tax
        lda #14
        sta $d800+20*40+6,x
@r:     rts
@late:  lda age+1                       ; the light goes down: frames 340 to 380
        cmp #1
        bne @r
        lda age
        sec
        sbc #84
        bcc @r
        lsr
        lsr
        lsr
        cmp #6
        bcs @r
        tax
        lda down,x
        sta $d020
        sta $d021
        lda up,x
        ldx #0
:       sta $d800+TOP*40,x
        sta $d800+TOP*40+104,x
        inx
        bne :-
        rts
down:   .byte 15, 12, 11, 0, 0, 0
up:     .byte 6, 6, 14, 14, 3, 1
rowl:   .repeat 9, I
        .byte <($d800 + (TOP + I) * 40)
        .endrepeat
rowh:   .repeat 9, I
        .byte >($d800 + (TOP + I) * 40)
        .endrepeat
        .macro TX s
        .repeat 40, I
        .if .strat(s, I) = 32
        .byte 220
        .else
        .byte .strat(s, I) - 64 + 220
        .endif
        .endrepeat
        .endmacro
small:  TX "      A RIDE ON THE ELECTRON BEAM       "
        .segment "TAB"
wob:    .incbin "ti_wob.bin"
