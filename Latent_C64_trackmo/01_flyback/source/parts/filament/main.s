; FLYBACK, part FILAMENT: the cathode of the gun gets hot, in time with the music. on: starts it, everything runs in the interrupt while the next parts are loaded
        .include "res.inc"
        .include "bars.inc"
        .export on
TOP     = 5
        .zeropage
heat:   .res 1                          ; 0 to 47
age:    .res 2
beatf:  .res 1
        .segment "SCREEN"
screen: .res 40*TOP, 0
        .incbin "fi_scr.bin"
        .res 40*(25-TOP-14), 0
        .segment "CHARS"
chars:  .incbin "fi_ch.bin"             ; 227 characters; the letters below are 228 to 253, made by on
        .code
on:     sei
        lda #$31
        sta $01
        ldx #0
:       lda $d008,x                     ; the machine's letters A to Z
        sta chars+227*8,x
        inx
        cpx #26*8
        bne :-
        lda #$35
        sta $01
        ldx #0
        stx heat
        stx age
        stx age+1
        stx beatf
        stx $d020
        stx $d021
        stx $d015
:       lda #8                          ; the halo's colour is in the colour RAM
        sta $d800,x
        sta $d900,x
        sta $da00,x
        lda #0
        sta $db00,x
        sta $dae8,x
        inx
        bne :-
        ldx #39
:       lda small,x
        sta screen+22*40,x
        dex
        bpl :-
        lda $dd00
        and #$fc
        sta $dd00
        lda ld_bank
        and #$fc
        sta ld_bank
        lda #<((screen & $3c00) >> 6 | (chars & $3800) >> 10)
        sta $d018
        lda #$d8
        sta $d016
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #251
        sta $d012
        lda #$1b
        sta $d011
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
        rts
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
        jsr mplay
        inc age
        bne :+
        inc age+1
:       lda age                         ; one step hotter every 12 frames
        and #15
        cmp #15
        bne :+
        lda heat
        cmp #40
        bcs :+
        inc heat
:       lda row                         ; the heart beats on rows 0 and 3 of a bar
        and #31
        beq @hit
        cmp #3
        beq @hit
        lda beatf
        beq :+
        lda fr
        and #1
        bne :+
        dec beatf
        jmp :+
@hit:   lda tick
        bne :+
        lda #7
        sta beatf
:       lda heat
        clc
        adc beatf
        lsr
        lsr
        tax
        lda core,x
        sta $d023
        lda body,x
        sta $d022
        lda halo,x
        ora #8
        cmp last
        beq @same
        sta last
        ldx #0
:       sta $d800+TOP*40,x
        sta $d800+TOP*40+$100,x
        sta $d800+TOP*40+14*40-256,x
        inx
        bne :-
@same:  lda age+1                       ; the line of text fades in after a second and out after eight
        bne @o
        lda age
        sec
        sbc #60
        bcc @x
        lsr
        lsr
        lsr
        cmp #6
        bcs @x
        tay
        lda tin,y
        bcc @set
@o:     cmp #1
        bne @x
        lda age
        sec
        sbc #200
        bcc @x
        lsr
        lsr
        lsr
        tay
        lda tout,y
@set:   ldx #39
:       sta $d800+22*40,x
        dex
        bpl :-
@x:     jmp irqout
last:   .byte 0
;       twelve degrees of heat
core:   .byte 0, 0, 9, 9, 2, 2, 8, 8, 10, 7, 7, 1, 1
body:   .byte 0, 0, 0, 9, 9, 9, 2, 2, 8, 8, 10, 10, 7
halo:   .byte 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2
tin:    .byte 0, 2, 2, 7, 7, 7
tout:   .byte 2, 2, 0, 0, 0, 0, 0, 0
        .macro TX s
        .repeat 40, I
        .if .strat(s, I) = 32
        .byte 0
        .else
        .byte .strat(s, I) - 65 + 227
        .endif
        .endrepeat
        .endmacro
small:  TX "           THE CATHODE HEATS UP         "
