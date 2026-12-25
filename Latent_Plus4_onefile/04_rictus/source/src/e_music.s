; RIPTIDE: the music player. Notes, instruments (a list of semitones, one per tick) and drums; called twice per frame, 12 ticks per step.
; Voice A: bass, kick, toms. Voice B: everything else, and the noise. music/song.py makes the data.
        .include "core.inc"
        .import smtrig
        .exportzp fh
        .export music, play, musicinit, mbar
f12     = $08
        .zeropage
fh:     .res 1                  ; high bits of voice A's pitch, for the column's kernel
mt:     .res 1                  ; ticks left in the step
mrow:   .res 1
mbar:   .res 1
ia:     .res 1                  ; place in the instrument
ib:     .res 1
na:     .res 1                  ; note
nb:     .res 1
da:     .res 1                  ; place in the drum tables, 0: none
db:     .res 1
dv:     .res 1
age:    .res 1                  ; ticks since the note of voice B began
mp:     .res 2
lo:     .res 1
hi:     .res 1
orda:   .res 6                  ; this bar: transposition and instrument of A; transposition and instruments 1, 2 of B
        .segment "CODE2"
musicinit:
        lda #0
        ldx #mrow-mt
        sta mbar
        sta mrow
        sta da
        sta db
        sta dv
        sta ia
        sta ib
        lda #1
        sta mt
        rts
music:
play:   dec mt
        beq step
        jmp tick
step:   lda #12
        sta mt
        ldx mbar
        lda mrow
        bne @in
        lda o_ta,x              ; a new bar
        sta orda
        lda o_ia,x
        sta orda+1
        lda o_tb,x
        sta orda+2
        lda o_ib,x
        sta orda+3
        lda o_ic,x
        sta orda+4
@in:    lda o_a,x
        jsr row
        beq @b                  ; 0: the note goes on
        cmp #$7f
        bne :+
        lda #0
        sta ia
        beq @b
:       clc
        adc orda
        sta na
        ldy orda+1
        lda i_pos,y
        sta ia
@b:     ldx mbar
        lda o_b,x
        jsr row
        beq @d
        cmp #$7f
        bne :+
        lda #0
        sta ib
        beq @d
:       ldy orda+3
        cmp #$80                ; the second instrument
        bcc :+
        and #$7f
        ldy orda+4
:       clc
        adc orda+2
        sta nb
        lda i_pos,y
        sta ib
        lda #0
        sta age
@d:     ldx mbar
        lda o_d,x
        jsr row
        beq @n
        tay
        lda d_a,y
        beq :+
        sta da
:       lda d_b,y
        beq :+
        sta db
:       lda d_v,y
        beq :+
        sta dv
:       lda d_s,y
        beq @n
        jsr smtrig
@n:     inc mrow
        lda mrow
        cmp #16
        bne tick
        lda #0
        sta mrow
        inc mbar
        lda mbar
        cmp #SONGEND
        bne tick
        lda #SONGLOOP
        sta mbar
tick:   lda #8
        sta mc
        ldy dv                  ; the kick pushes the rest aside
        beq @v
        lda d_vol,y
        bmi :+
        sta mc
        iny
        sty dv
        bne @v
:       lda #0
        sta dv
@v:     ldy ia                  ; voice A
        lda inst,y
        cmp #$81
        bne :+
        lda inst+1,y
        sta ia
        tay
        lda inst,y
:       cmp #$80
        beq @ka
        iny
        sty ia
        clc
        adc na
        tay
        lda f_lo,y
        sta lo
        lda f_hi,y
        ora #$10
        sta hi
        bne :+
@ka:    lda #0                  ; silent: the pitch stays
        sta hi
:       ldy da
        beq @a2
        lda d_reg,y
        beq @kend
        iny
        sty da
        ldy #0
        sty hi
        asl
        rol hi
        asl
        rol hi
        sta lo
        lda hi
        ora #$10
        sta hi
        bne @a2
@kend:  sta da
@a2:    lda hi
        and #$10
        beq :+
        ora mc
        sta mc
        lda lo
        sta $ff0e
        lda hi
        and #3
        sta fh
        ora f12
        sta $ff12
:       ldy ib                  ; voice B
        lda inst,y
        cmp #$81
        bne :+
        lda inst+1,y
        sta ib
        tay
        lda inst,y
:       cmp #$80
        beq @kb
        iny
        sty ib
        clc
        adc nb
        tay
        lda f_lo,y
        sta lo
        lda f_hi,y
        ora #$20
        sta hi
        inc age                 ; long tones swing a little
        lda age
        cmp #30
        bcc @b1
        cmp #250
        bcc :+
        lda #234
        sta age
:       and #15
        tay
        lda vib,y
        clc
        adc lo
        sta lo
        bcc :+
        inc hi
:       jmp @b1
@kb:    lda #0
        sta hi
@b1:    ldy db
        beq @b2
        lda d_reg,y
        beq @bend
        iny
        sty db
        cmp #1                  ; 1: a gap
        beq @kb2
        ldy #0
        sty hi
        asl
        rol hi
        asl
        rol hi
        sta lo
        lda hi
        ora #$40
        sta hi
        bne @b2
@kb2:   lda #0
        sta hi
        beq @b2
@bend:  sta db
@b2:    lda hi
        and #$60
        beq @out
        ora mc
        sta mc
        lda lo
        sta $ff0f
        lda hi
        and #3
        sta $ff10
@out:   lda smon                ; a sample has the volume register
        bmi :+
        lda mc
        sta $ff11
:       rts
row:    tay                     ; pattern A -> its byte of this step
        lda p_lo,y
        sta mp
        lda p_hi,y
        sta mp+1
        ldy mrow
        lda (mp),y
        rts
vib:    .byte 0,0,1,1,1,1,1,0,0,0,0,0,0,0,0,0
        .segment "MUSIC"
        .include "../gen/song.inc"
