; FLYBACK, part YOKE. In a picture tube two coils bend the beam and their fields add up: colour = P(h[x] + v[y]).
; Every raster line is a badline and shows line 0 of one of 8 screens x 8 character sets (v); the codes on the screens hold h.
; run: five scenes, each from its bar of the music to the next one's
        .include "res.inc"
        .include "bars.inc"
        .export run
DELAY = 37
DELAY2 = 2
DELAY3 = 1
YLINES = 192
GEN     = $f000                         ; unrolled code, made at the start of a scene
GENLEN  = 40*51+1
CAPSPR  = $ec00                         ; caption: 8 sprites, and the screen that holds their pointers
CAPSCR  = $ec00
wtab    = $ea00                         ; two pages
        .zeropage
sa:     .res 1
sx:     .res 1
sy:     .res 1
s01:    .res 1
p1:     .res 2
p2:     .res 2
src:    .res 2
dst:    .res 2
rec:    .res 2                          ; this picture's record
rec0:   .res 2
ta:     .res 2                          ; the scene's tables: fA, +$80 fD, +$100 gA, +$200 gD
back:   .res 1                          ; buffer to draw
want:   .res 1                          ; buffer to show
shows:  .res 1
left:   .res 2
left0:  .res 2
sc:     .res 1
tmp:    .res 1
fph:    .res 1
vb:     .res 1                          ; frames since the last picture
half:   .res 1
mode:   .res 1
frac:   .res 1
cyc:    .res 1
cycn:   .res 1
hp:     .res 1                          ; pictures of the neck: half a colour further after two, the next colour after four
kl:     .res 1
kh:     .res 1
capcol: .res 1
capt:   .res 1
capn:   .res 1
        .code
run:    jsr black
        lda #0
        sta sc
        sta want
        sta shows
        sta cyc
        sta mode
        sta half
        sta vb
        lda #1
        sta back
        lda #$35
        sta $01
        lda #0
        sta $d021
        sta $7fff
        lda #$d8                        ; multicolour, 40 columns
        sta $d016
        jsr capinit
        jsr setscene
        jsr caption
        jsr dispon
main:   lda sc                          ; over? the next scene has its bar
        asl
        tax
        lda row+1
        cmp ends+1,x
        bcc @go
        bne @next
        lda row
        cmp ends,x
        bcc @go
@next:  inc sc
        lda sc
        cmp #NSCENES
        bne :+
        jmp @end
:       jsr black                       ; without the display the change takes a third of the time
        jsr setscene
        jsr caption
        jsr dispon
@go:    lda sc
        asl
        tax
        lda ends,x                      ; the last three rows: darker and darker
        sec
        sbc row
        cmp #4
        bcs :+
        lda dimmed
        eor #1
        beq @p
        jsr darker
@p:     jmp @pic
:       lda #0
        sta dimmed
@pic:   jsr picture
:       lda vb                          ; at most 25 pictures per second
        cmp #2
        bcc :-
        sei
        lda vb
        ldx #0
        stx vb
        cli
        clc                             ; one record for every two frames, however long a picture took
        adc half
        lsr
        tax
        lda #0
        rol
        sta half
        txa
        beq @flip
@adv:   lda rec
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
        bne :+
        lda rec0
        sta rec
        lda rec0+1
        sta rec+1
        lda left0
        sta left
        lda left0+1
        sta left+1
:       dex
        bne @adv
@flip:  lda back
        sta want
        eor #1
        sta back
:       lda want                        ; until the interrupt has changed over
        cmp shows
        bne :-
        lda fresh
        beq @old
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
@old:   jmp main
@end:   lda #0
        sta capn
        jmp black
; every colour one step darker, once per picture
darker: lda sc
        asl
        tax
        lda ends+1,x                    ; the low byte may say so 256 rows too early
        cmp row+1
        beq :+
        clc
        lda row+1
        adc #1
        cmp ends+1,x
        bne @no
        lda row
        cmp #$f0
        bcc @no
:       lda #$35
        sta $01
        ldx bgcol
        lda dark,x
        sta bgcol
        lda #0
        sta cyc
        lda $d022
        and #15
        tax
        lda dark,x
        sta $d022
        lda $d023
        and #15
        tax
        lda dark,x
        sta $d023
        lda $d800
        and #7
        tax
        lda dark,x
        and #7
        ora #8
        ldx #39
:       sta $d800,x
        dex
        bpl :-
        lda #$34
        sta $01
@no:    rts
dark:   .byte 0, 12, 9, 14, 6, 11, 0, 8, 9, 0, 2, 0, 11, 5, 6, 12
dimmed: .byte 0
caption:lda sc
        asl
        tay
        ldx texts+1,y
        beq :+
        lda texts,y
        jmp captext
:       rts
texts:  .word tx0, tx1, tx2, 0, tx4
        .macro TEXT s                   ; 24 characters, screen codes
        .repeat 24, I
        .if .strat(s, I) >= 64
        .byte .strat(s, I) & 31
        .else
        .byte .strat(s, I)
        .endif
        .endrepeat
        .endmacro
tx0:    TEXT "        THE GUN         "
tx1:    TEXT "        THE NECK        "
tx2:    TEXT "       THE COILS        "
tx4:    TEXT "    THE SHADOW MASK     "
ends:   .word R_neck, R_bars, R_rubber, R_mask, R_phosphor-4
; the display starts
dispon:sei
        lda #$35
        sta $01
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #$17
        sta $d011
        lda #36
        sta $d012
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
        rts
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
        lda rec
        sta rec0
        lda rec+1
        sta rec0+1
        lda scenes+6,x
        sta left
        sta left0
        lda scenes+7,x
        sta left+1
        sta left0+1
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
        stx gB+2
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
        sta @t+1
        ldy ta+1
        iny
        sty @t+2
        lda mode                        ; walk: the table for the lines once for each buffer
        lsr
        bcc @nw
        txa
        pha
        lda #$34                        ; the tables may lie under the I/O area
        sta $01
        ldy #0
@t:     ldx $ffff,y
        lda d18a,x
        sta wtab,y
        lda d18b,x
        sta wtab+$100,y
        iny
        bne @t
        lda #$35
        sta $01
        pla
        tax
@nw:
        txa
        pha
        lda mode                        ; only if the steps change
        and #2
        cmp gmode
        beq :+
        sta gmode
        jsr gencode
:
        pla
        tax
        rts
hi:     .byte 0
; the code that writes the codes: for each of 40 columns ldy fcol+c, then 8 times lda code+step*k,y / sta screen k + c. Twice, one per buffer
gencode:lda #<GEN
        sta dst
        lda #>GEN
        sta dst+1
        lda #$40
        sta gscr
@buf:   ldx #0                          ; column
@col:   ldy #0
        lda #$ac                        ; ldy abs
        sta (dst),y
        iny
        txa
        clc
        adc #<fcol
        sta (dst),y
        iny
        lda #>fcol
        adc #0
        sta (dst),y
        iny
        lda #0
        sta gk
@k:     lda #$b9                        ; lda abs,y
        sta (dst),y
        iny
        lda mode                        ; steps of 8 instead of 16?
        and #2
        php
        lda gk
        asl
        asl
        asl
        plp
        bne :+
        asl
:       sta (dst),y
        iny
        lda #>code
        sta (dst),y
        iny
        lda #$8d                        ; sta abs
        sta (dst),y
        iny
        txa
        sta (dst),y
        iny
        lda gk
        asl
        asl
        clc
        adc gscr
        sta (dst),y
        iny
        inc gk
        lda gk
        cmp #8
        bne @k
        tya
        clc
        adc dst
        sta dst
        bcc :+
        inc dst+1
:       inx
        cpx #40
        bne @col
        ldy #0
        lda #$60
        sta (dst),y
        inc dst
        bne :+
        inc dst+1
:       lda gscr
        clc
        adc #$20
        sta gscr
        cmp #$80
        bne @buf
        rts
gmode:  .byte 255
gscr:   .byte 0
gk:     .byte 0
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
        sec
        sbc #1
        sta fph
        ldx #39
loopf:
fD:     ldy $ffff,x
        lda (p1),y
        sec
        sbc (p2),y                      ; carry set: fph is one less
        adc fph
        clc
fA:     adc $ffff,x
        sta fcol,x
        dex
        bpl loopf
codes:  lda back
        bne :+
        jsr GEN
        jmp :++
:       jsr GEN+GENLEN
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
        sta gB+1
        ldy #3
        lda (rec),y
        sta gM+1
        sta gN+1
        jsr targets
        ldx #YLINES-1
loopg:                                  ; two lines at a time: the product is the same for both
gD:     ldy $ffff,x
        lda (p1),y
        sec
        sbc (p2),y                      ; never negative, so the carry is set: the table is one less
        sta tmp
gA:     adc $ffff,x
        tay
gM:     lda d18a,y
gS:     sta gtab0,x
        dex
        lda tmp
        sec
gB:     adc $ffff,x
        tay
gN:     lda d18a,y
gR:     sta gtab0,x
        dex
        cpx #$ff
        bne loopg
        rts
; where the vertical values go: table of $D018 values, buffer
targets:lda #>gtab0
        clc
        adc back
        sta gS+2
        sta gR+2
        sta wS+2
        inc hp                          ; d18a, d18b: steps of 2; d18c to d18f: steps of 1, with the half colour in e and f. Two pages each
        lda mode
        and #2
        beq :+
        lda hp
        lsr
        and #1
        asl
        clc
        adc back
        asl
        adc #>d18c
        bne :++
:       lda back
        asl
        clc
        adc #>d18a
:
        sta gM+2
        sta gN+2
        lda #>wtab
        clc
        adc back
        sta w2+2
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
w2:     lda wtab,y                      ; position -> value for $D018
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
        lda #$c2                        ; first the bank, then the mode: the border is open and shows the bank's last byte
        sta $dd00
        lda #$17
        sta $d011
        lda #0
        sta $d015
        lda want
        cmp shows
        bne *+5
        jmp @nc
        lda cyc                         ; every second picture: turn the three colours
        bne *+5
        jmp @nc
        lda hp
        and #3
        beq *+5
        jmp @nc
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
        .repeat 40, I
        sta $d800+I
        .endrepeat
@nc:    lda #<irq2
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
@w:     ldx #5                          ; beside the picture, where the 8565's grey dot does not show
:       dex
        bne :-
        lda bgcol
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
shown:  lda #$7e                        ; 25 rows before line 247 and 24 before line 251: the border never closes. The mode is one that shows black
        sta $d011
        lda #0
        sta $d021
        lda #$c0                        ; the caption's sprites are in bank 3
        sta $dd00
        lda #<((CAPSCR & $3c00) >> 6)
        sta $d018
        lda capcol
        jsr capcolour
:       lda $d012
        cmp #248
        bcc :-
        lda #$76
        sta $d011
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #44
        sta $d012
        asl $d019
        jsr mplay
        jsr capstep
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
ring:   .byte 6,3,4,6,3
        .code
        .include "caption.inc"
        .segment "HALF"                 ; steps of 1: buffer 0 and 1 with the even sets, then with the odd ones, half a colour ahead
d18c:   .repeat 4, K
        .repeat 512, I
        .byte (((I >> 3) & 7) + 8 * (K & 1)) << 4 | (I & 6 | K >> 1) << 1
        .endrepeat
        .endrepeat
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
gtab0:  .res 256
gtab1:  .res 256
fcol:   .res 40
        .include "yoke_scenes.inc"
