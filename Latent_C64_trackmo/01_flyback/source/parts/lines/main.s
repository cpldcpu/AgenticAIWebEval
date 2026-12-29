; FLYBACK, part LINES: twelve raster lines are a surface. Height = wave + relief; the relief is a map with letters or a hill that follows a magnet.
; Every line is 40 pieces, each piece two characters chosen by the heights at its two ends. 25 pictures per second, two screens in turn. run: to its end
        .include "res.inc"
        .include "bars.inc"
        .export run
N       = 12
        .zeropage
prev:   .res 1
ln:     .res 1
t:      .res 1                          ; the waves' time
amp:    .res 1
back:   .res 1
want:   .res 1
shown:  .res 1
vb:     .res 1
scroll: .res 1                          ; letters: half characters
magnet: .res 1
mt:     .res 1
nlines: .res 1
xs:     .res 1
capn:   .res 1
capt:   .res 1
glowl:  .res 1
bar_:   .res 1
        .segment "SCREENS"
s0:     .res $400, 0
s1:     .res $400, 0
        .segment "CHARS"
chars:  .incbin "li_ch.bin"
        .segment "FONT"
font:   .res $200, 0                    ; 64 of the machine's own characters
        .code
run:    jsr black
        sei
        lda #$31
        sta $01
        ldx #0
:       lda $d000,x
        sta font,x
        lda $d100,x
        sta font+$100,x
        inx
        bne :-
        lda #$35
        sta $01
        ldx #0
        txa
:       sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        inx
        bne :-
        ldx #15
:       sta t,x
        dex
        bpl :-
        sta $d021
        sta $d015
        lda #255
        sta capn
        sta scroll
        lda #1
        sta back
        lda $dd00
        and #$fc
        ora #2
        sta $dd00
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #242
        sta $d012
        lda #$c8
        sta $d016
        lda #1
        sta $d019
        lda #$34
        sta $01
        jsr picture
        lda #$35
        sta $01
        lda #$1b
        sta $d011
:       lda $d012                       ; start above the split, with nothing pending
        cmp #100
        bne :-
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
main:   lda row+1                       ; over?
        cmp #>(R_room - 2)
        bcc :+
        bne @end
        lda row
        cmp #<(R_room - 2)
        bcs @end
:       jsr plan
        jsr picture
:       lda vb
        cmp #2
        bcc :-
        lda #0
        sta vb
        lda back
        sta want
        eor #1
        sta back
:       lda want
        cmp shown
        bne :-
        jmp main
@end:   jmp black
; ---- what is on: bar of the part in bar_
plan:   lda row
        sec
        sbc #<R_lines
        sta xs
        lda row+1
        sbc #>R_lines
        asl xs
        rol
        asl xs
        rol
        asl xs
        rol
        sta bar_
        tax
        lda t
        clc
        adc #3
        sta t
        lda bar_                        ; the first bar: one line after the other
        bne :+
        lda row
        sec
        sbc #<R_lines
        lsr
        cmp #N
        bcc @n
:       lda #N
@n:     sta nlines
        lda amps,x                      ; the waves
        sta amp
        lda #0
        sta magnet
        cpx #2                          ; bars 2 to 4: the letters come in, stand, and go
        bcc @cap
        cpx #5
        bcs @mag
        cpx #4
        beq @out
        lda scroll
        cmp #255
        bne :+
        lda #0
        sta scroll
:       cmp #82                         ; 41 characters
        bcs @cap
        inc scroll
        bne @cap
@out:   lda scroll
        cmp #190
        bcs @cap
        inc scroll
        inc scroll
        bne @cap
@mag:   lda #255
        sta scroll
        cpx #7
        beq @cap
        lda #1
        sta magnet
        inc mt
        lda mt
        cmp #160
        bcc @cap
        lda #0
        sta mt
@cap:   lda caps,x                      ; the line of text
        cmp capn
        beq @r
        sta capn
        ldy #0
        sty capt
        asl
        asl
        asl
        sta xs
        asl
        asl
        clc
        adc xs
        tax
:       lda texts,x
        sta s0+24*40,y
        sta s1+24*40,y
        inx
        iny
        cpy #40
        bne :-
@r:     rts
amps:   .byte 1, 3, 2, 1, 2, 1, 2, 0
caps:   .byte 0, 1, 0, 0, 0, 2, 2, 0
; ---- one picture into the hidden screen
picture:
        lda back
        asl
        asl
        clc
        adc #>s0
        sta scrh
        lda #0
        sta ln
pline:  ldx ln
        lda rowlo,x
        sta p0+1
        sta p2+1
        clc
        adc #40
        sta p1+1
        sta p3+1
        lda rowhi,x
        clc
        adc scrh
        sta p0+2
        sta p2+2
        adc #0
        sta p1+2
        lda rowlo,x                     ; the lower row may lie in the next page
        cmp #216
        lda p0+2
        adc #0
        sta p1+2
        sta p3+2
        cpx nlines
        bcc :+
        jmp pempty
:       lda amp                         ; the wave of this line
        asl
        clc
        adc #>wave
        sta w0+2
        sta w1+2
        lda t
        clc
        adc phase,x
        sta w0+1
        sta w1+1
        lda magnet
        bne @hill
        lda scroll
        cmp #255
        bne :+
        lda #0
:       lsr                             ; the map: a page for every line
        sta m0+1
        clc
        adc #0
        sta m1+1
        txa
        clc
        adc #>map
        sta m0+2
        sta m1+2
        jmp @go
@hill:  ldy mt                          ; distance of this line from the magnet
        txa
        asl
        sec
        sbc path+160,y
        bcs :+
        eor #$ff
        adc #1
:       lsr
        clc
        adc #>hill
        sta m0+2
        sta m1+2
        lda #0
        ror                             ; odd distance: the other half of the page
        clc
        adc #48
        sec
        sbc path,y
        sta m0+1
        sta m1+1
@go:    ldx #0
w0:     lda wave,x                      ; the height at the left edge
        clc
m0:     adc map,x
        tay
        lda shl4,y
        sta prev
        ldx #1
loop:
w1:     lda wave,x
        clc
m1:     adc map,x
        tay
        ora prev
        sta @i+1
        lda shl4,y
        sta prev
@i:     ldy #0
        lda topc,y
p0:     sta s0-1,x
        lda botc,y
p1:     sta s0+39,x
        inx
        cpx #41
        bne loop
        jmp pnext
pempty: ldx #40
        lda #0
p2:     sta s0-1,x
p3:     sta s0+39,x
        dex
        bne p2
pnext:  inc ln
        lda ln
        cmp #N
        beq :+
        jmp pline
:       rts
scrh:   .byte 0
phase:  .repeat N, I
        .byte (I * 23) & 63
        .endrepeat
rowlo:  .repeat N, I
        .byte <(I * 80 + $FFFF)
        .endrepeat
rowhi:  .repeat N, I
        .byte >(I * 80 + $FFFF)
        .endrepeat
; ---- under the last line: the text's characters, music, colours, the next screen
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
        nop                             ; the last line's right end is still being drawn
        nop
        nop
        nop
        nop
        lda #<((s0 & $3c00) >> 6 | (font & $3800) >> 10)
        sta $d018
        inc vb
@w:     bit $d011                       ; the text is shown up to line 250
        bmi @on
        lda $d012
        cmp #251
        bcc @w
@on:    lda want
        sta shown
        beq :+
        lda #<((s1 & $3c00) >> 6 | (chars & $3800) >> 10)
        .byte $2c
:       lda #<((s0 & $3c00) >> 6 | (chars & $3800) >> 10)
        sta $d018
        jsr mplay
        jsr colours
        jmp irqout
; the beam runs down the picture: one line in every other frame lights up and falls back
colours:lda fr
        lsr
        bcs @text
        inc glowl
        lda glowl
        cmp #N+4
        bcc :+
        lda #0
        sta glowl
:       tax
        cpx #N
        bcs :+
        lda #1
        jsr paint
:       lda glowl
        sec
        sbc #1
        bcc @text
        tax
        cpx #N
        bcs @text
        lda rest,x
        jsr paint
@text:  inc capt
        lda capt
        bne :+
        dec capt
:       lsr
        lsr
        cmp #16
        bcc :+
        lda #15
:       tax
        lda ramp,x
        ldx #39
:       sta $d800+24*40,x
        dex
        bpl :-
        rts
paint:  pha                             ; line X in colour A
        lda clo,x
        sta @a+1
        sta @b+1
        lda chi,x
        sta @a+2
        sta @b+2
        pla
        ldx #39
@a:     sta $d800,x
        dex
        bpl @a
        ldx #79
@b:     sta $d800,x
        dex
        cpx #39
        bne @b
        rts
ramp:   .byte 0,0,0,6,6,6,4,4,14,14,3,3,13,1,1,1
rest:   .byte 6,6,4,4,14,14,14,3,3,3,13,13
clo:    .repeat N, I
        .byte <($d800 + I * 80)
        .endrepeat
chi:    .repeat N, I
        .byte >($d800 + I * 80)
        .endrepeat
        .macro TX s
        .repeat 40, I
        .byte .strat(s, I) & 63
        .endrepeat
        .endmacro
texts:  TX "                                        "
        TX "    EVERY LINE CAN LEAVE ITS PLACE      "
        TX "       NOW HOLD A MAGNET TO IT          "
        .segment "TAB"
wave:   .incbin "li_wave.bin"
hill:   .incbin "li_hill.bin"
map:    .incbin "li_map.bin"
topc:   .incbin "li_top.bin"
botc:   .incbin "li_bot.bin"
path:   .incbin "li_path.bin"
        .align 256
shl4:   .repeat 256, I
        .byte (I & 15) << 4
        .endrepeat
