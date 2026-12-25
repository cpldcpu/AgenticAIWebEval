; Pattern: a torus with a pattern, turning about its own axis and rolling through itself, 50 pictures per second. 256 characters are all the
; pictures of 4 x 2 blocks; for every cell its eight blocks are looked up in eight tables, one for each bit. The light sits in the colours.
        .include "room.inc"
        .export enter
COL     = $0800
SCR     = $0c00
        .segment "CHR"
        .incbin "torus_chr.bin"
        .segment "TAB"
TX:     .res 4096               ; for each bit the pattern twice, 512 bytes
        .zeropage
ul:     .res 1                  ; the way along the ring, and around the tube
uh:     .res 1
vh:     .res 1
on:     .res 1
pn:     .res 1                  ; the pattern that comes in
pi:     .res 1                  ; its next place
pc:     .res 1                  ; places to go; 0: none
dm:     .res 1                  ; how dark
dk:     .res 1
s:      .res 2
d:      .res 2
        .code
irq:    SAVE
        lda $ff1d               ; late?
        cmp #112
        bcc :+
        inc DBG+6
        sta DBG+7
:       jsr play
        lda on
        bne :+
        jmp @x
:       lda ul
        clc
        adc #160
        sta ul                  ; one step in every picture: 5 of 8 along the ring, the others around the tube
        bcc :+
        inc uh
        bcs :++
:       inc vh
:       lda pc
        beq @n
        ldy #3                  ; four places of the new pattern a frame, scattered
@p:     ldx pi
        jsr place
        lda pi
        clc
        adc #101
        sta pi
        dey
        bpl @p
        dec pc
@n:     lda vh                  ; 16 steps along the ring are one around the tube: a slight screw, but no jump
        asl
        asl
        asl
        asl
        clc
        adc uh
        tax
        .include "torus_code.inc"
@x:     STAMP
        LEAVE
; place X of pattern pn into the tables
place:  lda pn
        clc
        adc #>PAT
        sta @g+2
@g:     lda PAT,x
        beq @0
        .repeat 8,I
        lda #1<<I
        sta TX+I*512,x
        sta TX+I*512+256,x
        .endrepeat
        rts
@0:     .repeat 8,I
        sta TX+I*512,x
        sta TX+I*512+256,x
        .endrepeat
        rts
enter:  ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        tax
:       .repeat 4,I
        sta COL+I*$100,x
        sta SCR+I*$100,x
        .endrepeat
        .repeat 16,I
        sta TX+I*$100,x
        .endrepeat
        inx
        bne :-
:       jsr place
        inx
        bne :-
        jsr waitgo
        lda #8
        sta dm
        sei
        SETW $fffe, irq
        lda #104
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
        lda #0
        sta $ff15
        sta $ff19
        sta b12
        lda fh
        sta $ff12
        lda #$20
        sta $ff13
        lda #>COL
        sta $ff14
        lda #$88
        sta $ff07
        lda #$1b
        sta $ff06
        inc on
        cli
@i:     dec dm                  ; the light comes on
        jsr light
        lda dm
        bne @i
        ldx #1
@pat:   stx pn
        txa
        asl
        clc
        adc #R_TEX
        sta s
@w:     lda mbar                ; a new pattern every two bars
        cmp s
        bcc @w
        lda #64
        sta pc
        ldx pn
        inx
        cpx #4
        bne @pat
@e:     lda mbar
        cmp #E_TEX-1
        bcc @e
@f:     lda mrow
        cmp #7
        bcc @f
@o:     inc dm
        jsr light
        lda dm
        cmp #8
        bne @o
:       lda mbar
        cmp #E_TEX
        bcc :-
        jmp black
; all colours dm steps darker
light:  lda dm
        asl
        asl
        asl
        asl
        sta dk
        ldx #0
ll:     .repeat 4,I
        .scope
        lda ATT+I*$100,x
        beq n
        sec
        sbc dk
        bcs :+
        lda #0
:       sta COL+I*$100,x
n:
        .endscope
        .endrepeat
        inx
        beq :+
        jmp ll
:       rts
        .align 256
PAT:    .incbin "torus_tex.bin"
ATT:    .incbin "torus_att.bin"
        .res 24
