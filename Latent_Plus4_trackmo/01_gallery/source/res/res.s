; GALLERY, resident part ($1000-$17FF, unpacker's table $0200): obeys the script on the disk, unpacks from the disk while the music plays,
; shows the wall label. Commands: 0 packed piece (Exomizer, backwards, knows its place), 1 address: call it.
LDSPLIT = 1
        .include "bars.inc"
        .export mt, stop, main, play, fh, b12, black, label_on, label_off, label_dim, waitgo, mbar, mrow, mc, sect, go, get_crunched_byte, wait, fr, untilbar, ld_init, irqout
        .export drvcode, drv51, drvmax
        .import decrunch
DBG     = $0340                         ; "DBG!", frames (2), late (1), ...
CARD    = 4                             ; the label's first row
ROWS    = 8
        .segment "ZEROPAGE": zeropage
ld_src: .res 2
ld_cnt: .res 1
ld_x:   .res 1
        .res 2
        .res 9                          ; $08: the unpacker
fr:     .res 1                          ; frames
fh:     .res 1                          ; high bits of voice 1's pitch, for $FF12
b12:    .res 1                          ; the rest of $FF12
mt:     .res 1                          ; frames left in the step
mrow:   .res 1
mbar:   .res 1
sect:   .res 1                          ; exhibit
go:     .res 1                          ; 1: the room is there
ia:     .res 1
ib:     .res 1
na:     .res 1
nb:     .res 1
da:     .res 1
db:     .res 1
dv:     .res 1
age:    .res 1
mp:     .res 2
lo:     .res 1
hi:     .res 1
orda:   .res 5
mc:     .res 1                          ; volume and voices
lv:     .res 1                          ; label: darkness 0-8
ld:     .res 1                          ; its direction
lt:     .res 1                          ; frames it has been readable, up to 255
        .segment "INIT"
        .include "../../../tools/load.inc"
        .segment "INIT"
drvcode:.incbin "../build/drive.bin"
drv51:  .incbin "../build/drive51.bin"
drvmax  = 832
        .segment "RES"
main:   jsr ld_get                      ; the script
        tay
        beq @piece
        jsr ld_get
        sta @call+1
        jsr ld_get
        sta @call+2
@call:  jsr $ffff
        jmp main
@piece: jsr decrunch
        jmp main
get_crunched_byte:                      ; the unpacker needs carry and overflow as they were
        php
        jsr ld_get
        plp
        rts
wait:   lda fr                          ; X frames
:       cmp fr
        beq :-
        dex
        bne wait
        rts
stop:   jmp stop                        ; the end of the script
waitgo: lda go                          ; until the music reaches the room's part
        bne waitgo
        rts
untilbar:                               ; to nearly the end of the bar whose number follows on the disk
        jsr ld_get
        sta uw+1
:       lda mbar
uw:     cmp #0
        bcc :-
        bne :+
        lda mrow
        cmp #7
        bcc :-
:       rts
; ---------------------------------------------------------------- nothing to see
black:  sei
        lda #<blk
        sta $fffe
        lda #>blk
        sta $ffff
        lda #$0b
        sta $ff06
        lda #0
        sta $ff19
        sta $ff15
        sta b12
        lda #230
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        cli
        rts
blk:    pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
        lda #$0b
        sta $ff06
        jsr play
irqout: pla
        tay
        pla
        tax
        pla
        rti
; ---------------------------------------------------------------- the wall label: characters at $0400, colours $0800 (kept in lcol), text $0C00
label_on:
        lda #8
        sta lv
        lda #$ff
        sta ld
        lda #0
        sta lt
        ldx #ROWS*20
:       lda $0800+CARD*40-1,x           ; the colours as they shall be; the screen starts dark
        sta lcol-1,x
        lda $0800+CARD*40+ROWS*20-1,x
        sta lcol+ROWS*20-1,x
        dex
        bne :-
        jsr shade
        jsr black
        sei
        lda #<lirq
        sta $fffe
        lda #>lirq
        sta $ffff
        lda #$04
        sta $ff13
        lda #$08
        sta $ff14
        sta $ff07                       ; 40 columns, one colour
        cli
        rts
label_off:                              ; at least three seconds and a half to read it, then to the end of the bar
        lda lt
        cmp #175
        bcc label_off
        lda #1
        sta go
:       ldx sect
        ldy mbar
        iny
        tya
        cmp v_e,x
        bne :-
        lda mrow
        cmp #11
        bcc :-
label_dim:                              ; the card goes dark now
        lda #1
        sta ld
:       lda lv
        cmp #8
        bne :-
        jmp black
lirq:   pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
        lda $ff1c
        lsr
        bcs @up
        lda $ff1d
        cmp #200
        bcs @up
        lda #$0b                        ; below the card: display off, the loader gets the time
        sta $ff06
        lda #$03                        ; next: line 280
        sta $ff0a
        lda #<280
        sta $ff0b
        cli                             ; nothing here is urgent
        jsr play
        inc lt
        bne :+
        dec lt
:       lda fr
        and #1
        bne @o
        lda lv
        clc
        adc ld
        cmp #9
        bcs @o
        sta lv
        jsr shade
@o:     jmp irqout
@up:    lda #$1b
        sta $ff06
        lda #$02
        sta $ff0a
        lda #(CARD+ROWS)*8+5
        sta $ff0b
        jmp irqout
shade:  lda lv                          ; the colours, lv steps darker
        asl
        asl
        asl
        asl
        sta mp
        ldx #ROWS*20
@l:     lda lcol-1,x
        sec
        sbc mp
        bcs :+
        lda #0
:       ldy lv
        cpy #8
        bne :+
        lda #0
:       sta $0800+CARD*40-1,x
        lda lcol+ROWS*20-1,x
        sec
        sbc mp
        bcs :+
        lda #0
:       cpy #8
        bne :+
        lda #0
:       sta $0800+CARD*40+ROWS*20-1,x
        dex
        bne @l
        rts
; ---------------------------------------------------------------- music, once in each frame
play:   inc fr
        inc DBG+4
        bne :+
        inc DBG+5
:       dec mt
        beq step
        jmp tick
step:   lda #6
        sta mt
        ldx mbar
        lda mrow
        bne @in
        lda o_ta,x                      ; a new bar
        sta orda
        lda o_ia,x
        sta orda+1
        lda o_ib,x
        sta orda+2
        lda o_ic,x
        sta orda+3
@in:    lda o_a,x
        jsr row
        beq @b                          ; 0: the note goes on
        clc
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
:       ldy orda+2
        cmp #$80                        ; the second instrument
        bcc :+
        and #$7f
        ldy orda+3
:       sta nb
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
        beq @n
        sta dv
@n:     inc mrow
        lda mrow
        cmp #16
        bne tick
        lda #0
        sta mrow
        ldy mbar
        iny
        tya
        ldx sect
        cmp v_e,x                       ; the end of the waiting bars
        bne @nb
        ldy v_s,x
        lda go
        beq @nb                         ; the disk is still busy: once more
        ldy v_e,x
        inc sect
        dec go
@nb:    cpy #SONGEND
        bne :+
        ldy #SONGLOOP
:       sty mbar
tick:   lda #8
        sta mc
        ldy dv                          ; volume: drums push the rest aside, or strings that were struck
        beq @v
        lda d_vol,y
        bmi :+
        sta mc
        iny
        sty dv
        bne @v
:       lda d_vol-1,y
        sta mc
@v:     ldy ia                          ; voice 1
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
@ka:    lda #0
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
        ora b12
        sta $ff12
:       ldy ib                          ; voice 2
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
        inc age                         ; long tones swing a little
        lda age
        cmp #15
        bcc @b1
        cmp #250
        bcc :+
        lda #242
        sta age
:       lsr
        and #3
        tay
        lda vib,y
        clc
        adc lo
        sta lo
        bcc @b1
        inc hi
        bcs @b1
@kb:    lda #0
        sta hi
@b1:    ldy db
        beq @b2
        lda d_reg,y
        beq @bend
        iny
        sty db
        cmp #1                          ; 1: a gap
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
@out:   lda mc
        sta $ff11
        rts
row:    tay
        lda p_lo,y
        sta mp
        lda p_hi,y
        sta mp+1
        ldy mrow
        lda (mp),y
        rts
vib:    .byte 0,1,1,0
lcol    = $1698
        .assert * <= lcol, lderror, "the label's colours"
        .segment "SONG"
        .include "../gen/song.inc"
        .assert * <= $FD00, lderror, "song too long"
