; ---------------------------------------------------------------- once, before the first picture
boot:   lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        ldx #2                  ; zero page
        lda #0
:       sta $00,x
        inx
        bne :-
        sta $d020
        sta $d021
        sta $d015
        sta $d017
        sta $d01b
        sta $d01c
        sta $d01d
        lda #$0b                ; no picture while the tables are made
        sta $d011
        lda #$03
        sta $dd02
        ; mul table: 64 positions x 128 differences, value = 55 + (d - 64) * t / 63
        ldx #0
mrow:   lda mullo,x
        sta tmp
        lda mulhi,x
        sta tmp+1
        lda mstartl,x
        sta tdst
        lda mstarth,x
        sta tdst+1
        ldy #0
mcol:   lda tdst+1
        sta (tmp),y
        lda tdst
        clc
        adc mstepl,x
        sta tdst
        lda tdst+1
        adc mstepl+64,x
        sta tdst+1
        iny
        bpl mcol
        inx
        cpx #64
        bne mrow
        ldx #0                  ; colours and characters of the lower picture
:       lda #0
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $dae8,x
        inx
        bne :-
        lda #<wavesrc
        sta wbase
        lda #>wavesrc
        sta wbase+1
        ldx #167                ; at rest: nothing
        lda #0
:       sta av,x
        dex
        cpx #$ff
        bne :-
        lda #<shapes
        sta cp
        lda #>shapes
        sta cp+1
        lda #<script
        sta zscr
        lda #>script
        sta zscr+1
        lda #$ff
        sta whlast
        jsr setamp
        lda #1
        sta tdirty
        jsr musicinit
        ldx #15
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        jsr engine
        lda #$1b
        sta $d011
        lda #IRQLINE
        sta $d012
        lda #1
        sta $d01a
        asl $d019
        rts

        .rodata
dbg:    .byte "DBG!", 0,0,0,0,0,0,0,0,0,0,0,0
mstepl: .incbin "gen_mul.bin"   ; step lo, hi; start lo, hi (64 each)
mstartl = mstepl + 128
mstarth = mstepl + 192
        .include "gen.inc"
        .segment "LOWER"
        .incbin "gen_lower.bin"
        .code
