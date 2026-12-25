; FLYBACK, prototype of the part YOKE. In a picture tube two coils bend the beam and their fields add up: colour = P(h[x] + v[y]).
; Every raster line is a badline and shows line 0 of one of 8 screens x 8 character sets (v); the codes on the screens hold h.
        .export start
        .macpack longbranch
DELAY = 43
DELAY2 = 0
DELAY3 = 1
YLINES = 192
        .zeropage
sa:     .res 1
sx:     .res 1
sy:     .res 1
p1:     .res 2
p2:     .res 2
src:    .res 2
dst:    .res 2
rec:    .res 2                  ; this picture's record
ta:     .res 2                  ; the scene's tables: fA, +$80 fD, +$100 gA, +$200 gD
back:   .res 1                  ; buffer to draw
want:   .res 1                  ; buffer to show
shows:  .res 1
left:   .res 2
sc:     .res 1
tmp:    .res 1
fph:    .res 1
gph:    .res 1
vb:     .res 1
s01:    .res 1
mode:   .res 1
frac:   .res 1
cyc:    .res 1
cycn:   .res 1
kl:     .res 1
kh:     .res 1

        .segment "BASIC"
        .word next
        .word 10
        .byte $9e, "2061", 0
next:   .word 0

        .code
start:  sei
        lda #$35
        sta $01
        ldx #$ff
        txs
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d015
        sta $d020
        sta $d021
        sta $7fff
        sta $79ff
        lda #$c6                ; bank 1
        sta $dd00
        lda #$3f
        sta $dd02
        ldx #0
        lda #$0f                ; colour 3 of the four comes from colour RAM
:       sta $d800,x
        inx
        bne :-
        lda #$d8                ; multicolour, 40 columns
        sta $d016
        lda #0
        sta want
        sta shows
        sta sc
        sta vb
        lda #1
        sta back
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        ldx #24                         ; sound: a sawtooth, as the current in a deflection coil
        lda #0
:       sta $d400,x
        dex
        bpl :-
        lda #$f0
        sta $d406
        lda #$21
        sta $d404
        lda #$05
        sta $d40c
        lda #$20
        sta $d408
        lda #$0f
        sta $d418
        lda #0                          ; part 1, the slow beam
        sta $d011
        lda #<beamdat
        sta bp
        lda #>beamdat
        sta bp+1
        lda #<BEAMFRAMES
        sta bleft
        lda #>BEAMFRAMES
        sta bleft+1
        jsr beamnext
        lda #<birq1
        sta $fffe
        lda #>birq1
        sta $ffff
        lda #9
        sta $d012
        lda #1
        sta $d01a
        asl $d019
        cli
:       lda bleft
        ora bleft+1
        bne :-
        sei
        ldx #0
@fade:  ldy #3
:       lda #100
:       cmp $d012
        bne :-
:       cmp $d012
        beq :-
        dey
        bne :---
        lda fades,x
        sta $d020
        cpx #5
        beq :+
        inx
        bne @fade
:       lda #0
        sta $d404
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #$17
        sta $d011
        lda #36
        sta $d012
        asl $d019
        lda #0
        sta vb
        jsr setscene
        lda #$35
        sta $01
        asl $d019                       ; one may be pending since long ago
        lda #$34
        sta $01
        cli
main:   jsr picture
:       lda vb                  ; 25 pictures per second: wait until the last one was up for two frames
        cmp #2
        bcc :-
        lda #0
        sta vb
        lda back
        sta want
        eor #1
        sta back
:       lda want                ; until the interrupt has changed over
        cmp shows
        bne :-
        lda fresh
        beq :++
        lda #0
        sta fresh
        lda #$35
        sta $01
        lda sc
        asl
        asl
        asl
        asl
        tax
        lda scenes+8,x
        sta bgcol
        lda scenes+9,x
        sta $d022
        lda scenes+10,x
        sta $d023
        lda scenes+11,x
        ora #8
        ldx #39
:       sta $d800,x
        dex
        bpl :-
        lda mode
        and #4
        sta cyc
        lda #$34
        sta $01
:
        lda rec
        clc
        adc #8
        sta rec
        bcc :+
        inc rec+1
:       lda left
        bne :+
        dec left+1
:       dec left
        lda left
        ora left+1
        bne main
        inc sc
        lda sc
        cmp #NSCENES
        bne :+
        lda #0
        sta sc
:       jsr setscene
        jmp main
nmi:    rti
fades:  .byte 1,3,14,6,0,0

setscene:
        lda #$35
        sta $01
        lda sc
        asl
        asl
        asl
        asl
        tax
        lda scenes,x
        sta ta
        lda scenes+1,x
        sta ta+1
        lda scenes+2,x
        sta rec
        lda scenes+3,x
        sta rec+1
        lda scenes+4,x
        sta src
        lda scenes+5,x
        sta src+1
        lda scenes+6,x
        sta left
        lda scenes+7,x
        sta left+1
        lda #0                          ; black while the characters are exchanged
        sta $d022
        sta $d023
        sta bgcol
        sta cyc
        lda #1
        sta fresh
        ldy scenes+12,x
        lda #8
        ldx #39
:       sta $d800,x
        dex
        bpl :-
        ldx ta+1                ; put the scene's tables into the inner loops
        stx fA+2
        stx fD+2
        lda ta
        sta fA+1
        sta gA+1
        sta gD+1
        clc
        adc #$80
        sta fD+1
        lda #0
        sta cycn
        ldx ta+1
        jsr flags
        inx
        stx gA+2
        inx
        stx gD+2
        lda #$34                ; tables may lie under the I/O area
        sta $01
        lda #$40                ; the 8 character sets: line 0 of every character
        sta dst+1
        lda #0
        sta dst
        ldx #8
@set:   ldy #0
@c:     sty tmp
        lda (src),y
        pha
        tya                     ; code * 8
        ldy #0
        sty hi
        asl
        rol hi
        asl
        rol hi
        asl
        rol hi
        tay
        lda hi
        clc
        adc dst+1
        sta p1+1
        lda #0
        sta p1
        lda tmp
        and #$7f
        cmp #5
        pla
        bcc @skip               ; a screen lies there
        sta (p1),y
@skip:  ldy tmp
        iny
        bne @c
        inc src+1
        lda dst+1
        clc
        adc #8
        sta dst+1
        dex
        bne @set
        rts
;       Y: bit 0 = walk, bit 1 = steps of 1 instead of 2, bit 2 = turn the three colours
flags:  sty mode
        stx w1+2
        lda ta
        sta w1+1
        sta w2+1
        ldy ta+1
        iny
        sty w2+2
        txa
        pha
        lda mode
        and #2
        beq @two
        lda #8
        .byte $2c
@two:   lda #16
        sta tmp
        lda #0
        clc
        ldx #0
@p:     sta cA+1,x
        sta cB+1,x
        adc tmp
        inx
        inx
        inx
        inx
        inx
        inx
        cpx #48
        bne @p
        pla
        tax
        rts
hi:     .byte 0
bgcol:  .byte 0
fresh:  .byte 0

; ---- one picture into the hidden buffer
picture:
        lda mode
        lsr
        bcc sums
        jmp walk
sums:
        ldy #0
        lda (rec),y             ; factor for h
        jsr factor
        ldy #4
        lda (rec),y
        clc
        adc ta
        sta fA+1
        ldy #2
        lda (rec),y
        sta fph
        ldx #39
loopf:
fD:     ldy $ffff,x
        lda (p1),y
        sec
        sbc (p2),y
        clc
        adc fph
        clc
fA:     adc $ffff,x
        sta fcol,x
        dex
        bpl loopf
codes:  lda back
        bne codeb
        ldx #39
loop0:    ldy fcol,x
cA:
        .repeat 8, K
        lda code+16*K,y
        sta $4000+$400*K,x
        .endrepeat
        dex
        bmi :+
        jmp loop0
codeb:    ldx #39
loop1:    ldy fcol,x
cB:
        .repeat 8, K
        lda code+16*K,y
        sta $6000+$400*K,x
        .endrepeat
        dex
        bmi :+
        jmp loop1
:       lda mode
        lsr
        bcc :+
        jmp walk2
:       ldy #1
        lda (rec),y
        jsr factor
        ldy #5
        lda (rec),y
        clc
        adc ta
        sta gA+1
        ldy #3
        lda (rec),y
        sta gM+1
        jsr targets
        ldx #YLINES-1
loopg:
gD:     ldy $ffff,x
        lda (p1),y
        sec
        sbc (p2),y                      ; never negative, so the carry is set: the table is one less
gA:     adc $ffff,x
        tay
gM:     lda d18a,y
gS:     sta gtab0,x
        dex
        cpx #$ff
        bne loopg
        rts
; where the vertical values go: table of $D018 values, buffer
targets:lda #>gtab0
        clc
        adc back
        sta gS+2
        sta wS+2
        lda mode                        ; d18a, d18b: steps of 2; d18c, d18d: steps of 1. Two pages each
        and #2
        clc
        adc back
        asl
        adc #>d18a
        sta gM+2
        sta wM+2
        rts
; walk: h[x] = Tx[p], p += k
walk:   ldy #0
        lda (rec),y
        sta frac
        iny
        lda (rec),y
        pha
        iny
        lda (rec),y
        sta kl
        iny
        lda (rec),y
        sta kh
        pla
        tay
        ldx #0
w1:     lda $ffff,y
        sta fcol,x
        lda frac
        clc
        adc kl
        sta frac
        tya
        adc kh
        tay
        inx
        cpx #40
        bne w1
        jmp codes
walk2:  jsr targets
        ldy #4
        lda (rec),y
        sta frac
        iny
        lda (rec),y
        pha
        iny
        lda (rec),y
        sta kl
        iny
        lda (rec),y
        sta kh
        pla
        tay
        ldx #0
w2:     lda $ffff,y
        sta wM+1
wM:     lda d18a
wS:     sta gtab0,x
        lda frac
        clc
        adc kl
        sta frac
        tya
        adc kh
        tay
        inx
        cpx #YLINES
        bne w2
        rts
factor: sta p1                  ; p1[y] - p2[y] = A * y / 256
        eor #$ff
        sta p2
        lda #>sqa
        sta p1+1
        lda #>sqb
        sta p2+1
        rts

; ---- the display
irq1:   sta sa
        stx sx
        sty sy
        lda $01
        sta s01
        lda #$35
        sta $01
        lda want
        cmp shows
        beq :+++
        lda cyc                         ; every second picture: turn the three colours
        beq :+++
        lda want
        bne :+++
        ldx cycn
        inx
        cpx #3
        bne :+
        ldx #0
:       stx cycn
        lda ring,x
        sta $d022
        lda ring+1,x
        sta $d023
        lda ring+2,x
        ora #8
        ldx #39
:       sta $d800,x
        dex
        bpl :-
:
        lda #<irq2
        sta $fffe
        lda #>irq2
        sta $ffff
        lda #50
        sta $d012
        asl $d019
:       lda $d012
        cmp #49
        bne :-
        tsx
        cli
        .repeat 50
        nop
        .endrepeat
        jmp *                           ; too late for this frame: wait for the next one
        .segment "PAGED"
irq2:   txs
        ldx #8
:       dex
        bne :-
        bit $00
        lda $d012
        cmp $d012
        beq :+
:       inc vb
        lda want
        sta shows
        beq @a
        lda gtab1
        sta $d018
        ldy want                        ; is 1, and takes 3 cycles
        bne @w                          ; both ways take 16 cycles
@a:     lda gtab0
        sta $d018
        ldy #0
        nop
@w:     lda bgcol
        sta $d021
        ldx #DELAY
:       dex
        bne :-
        .repeat DELAY2
        nop
        .endrepeat
        .if DELAY3
        bit $00
        .endif
        cpy #0
        beq :+
        jmp show1
:       jmp show0
shown:  lda #$07                ; no picture below: the last lines are border anyway
        sta $d011
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #36
        sta $d012
        lda #$17
        sta $d011
        asl $d019
        jsr beat
        lda cyc
        bne :+
        lda #47                         ; no colours to turn: later is soon enough
        sta $d012
:       lda s01
        sta $01
        lda sa
        ldx sx
        ldy sy
        rti
; a placeholder for the music: 16 steps of 6 frames, bass, kick, arpeggio
beat:   dec bt
        bpl @run
        lda #5
        sta bt
        inc bs
        lda bs
        and #15
        tax
        lda bs
        lsr
        lsr
        lsr
        lsr
        and #3
        tay
        lda root,y
        sta rt
        lda bassp,x
        beq :+
        lda #$20
        sta $d404
        ldy rt
        lda nlo,y
        sta $d400
        lda nhi,y
        sta $d401
        lda #$09
        sta $d405
        lda #$a4
        sta $d406
        lda #$21
        sta $d404
:       txa
        and #3
        bne @run
        lda #$18
        sta kf
        lda #$08
        sta $d40b
        lda #$08
        sta $d40c
        lda #0
        sta $d40d
        lda #$11
        sta $d40b
@run:   lda kf
        beq :+
        sta $d408
        sec
        sbc #4
        bcs :+
        lda #0
:       sta kf
        inc ap
        lda ap
        and #3
        tay
        lda arpn,y
        clc
        adc rt
        adc #24
        tay
        lda nlo,y
        sta $d40e
        lda nhi,y
        sta $d40f
        lda ap
        and #$1f
        sta $d411
        lda #$00
        sta $d413
        lda #$40
        sta $d414
        lda #$41
        sta $d412
        lda bs                          ; the filter opens and closes
        asl
        asl
        clc
        adc #20
        and #$7f
        sta $d416
        lda #$f1
        sta $d417
        lda #$1f
        sta $d418
        rts
bt:     .byte 0
bs:     .byte 255
rt:     .byte 0
kf:     .byte 0
ap:     .byte 0
root:   .byte 9, 5, 0, 7
bassp:  .byte 1,0,0,1,0,0,1,0,1,0,0,1,0,1,1,0
arpn:   .byte 0, 7, 12, 15
        .include "notes.inc"
ring:   .byte 6,3,4,6,3
        .include "beam.inc"
        .segment "SHOW"
        .include "yoke_gen.inc"
        .segment "ALIGNED"
        .align 256
code:   .incbin "code.bin"
sqa:    .incbin "sqa.bin"
sqb:    .incbin "sqb.bin"
d18a:   .repeat 512, I
        .byte ((I >> 4) & 7) << 4 | ((I >> 1) & 7) << 1
        .endrepeat
d18b:   .repeat 512, I
        .byte (((I >> 4) & 7) + 8) << 4 | ((I >> 1) & 7) << 1
        .endrepeat
d18c:   .repeat 512, I
        .byte ((I >> 3) & 7) << 4 | (I & 6) << 1          ; the even sets
        .endrepeat
d18d:   .repeat 512, I
        .byte (((I >> 3) & 7) + 8) << 4 | (I & 6 | 1) << 1  ; the odd sets are half a colour ahead
        .endrepeat
gtab0:  .res 256
gtab1:  .res 256
fcol:   .res 40
        .include "yoke_scenes.inc"
