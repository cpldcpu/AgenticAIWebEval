; ---- once per frame, from line 247: open the lower border, colours of the text, joystick, sound
        .segment "MORE"
irq:    pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        asl $d019
:       lda $d012
        cmp #249
        bcc :-
        lda #$33
        sta $d011
        ldx tnow
        ldy asked,x
        jsr lcol
        inc frame
        bne :+
        inc frame+1
:       lda $dc00
        eor #$ff
        and #$1f
        sta joy
        ldx #1                  ; the lines become brighter or darker
:       lda tnow,x
        cmp tgoal,x
        beq :++
        bcs :+
        inc tnow,x
        bne :++
:       dec tnow,x
:       dex
        bpl :---
:       lda $d012
        cmp #252
        bcc :-
        lda #$3b
        sta $d011
:       bit $d011               ; line 262, between the two lines of text
        bpl :-
:       lda $d012
        cmp #6
        bcc :-
        ldx tnow+1
        ldy said,x
        jsr lcol
        jsr music
        lda $d019
        and #1
        beq :+
        inc late
        asl $d019               ; (else a late start would go on forever)
:       pla
        sta $01
        pla
        tay
        pla
        tax
        pla
nmi:    rti
lcol:   sty $d027
        sty $d028
        sty $d029
        sty $d02a
        sty $d02b
        sty $d02c
        sty $d02d
        sty $d02e
        rts
asked:  .byte 0,0,0,0,11,11,11,11,12,12,12,12,15,15,15,15
said:   .byte 0,0,0,0,9,9,9,9,10,10,10,10,7,7,7,7

; ---- the beginning. This code lies where the sprites will be
        .segment "INIT"
init:   lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d011
        sta $d020
        sta $d021
        sta $d015
        ldx #2
:       sta $00,x
        inx
        bne :-
        ldx #0
:       sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        sta SCR,x
        sta SCR+$100,x
        sta SCR+$200,x
        sta SCR+$300,x
        sta $0200,x
        sta $0300,x
        sta $0400,x
        sta $0500,x
        sta $0600,x
        sta $0700,x
        inx
        bne :-
        ldx #24
:       sta $d400,x
        dex
        bpl :-
        ldx #3
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        lda #<(SCR+8)           ; only the cells of the face have colours: beside it lie weights
        sta p
        lda #>(SCR+8)
        sta p+1
        ldx #24
c1:     ldy #23
c2:     lda #$9a
        sta (p),y
        lda p+1
        pha
        clc
        adc #>($d800-SCR)
        sta p+1
        lda #7
        sta (p),y
        pla
        sta p+1
        dey
        bpl c2
        lda p
        clc
        adc #40
        sta p
        bcc :+
        inc p+1
:       dex
        bne c1
        ldx #7
:       txa
        clc
        adc #(SPR-BM)/64
        sta SCR+$3f8,x
        txa
        asl
        tay
        lda sprx,x
        sta $d000,y
        lda #253
        sta $d001,y
        dex
        bpl :-
        lda #$80
        sta $d010
        lda #0
        sta $d017
        sta $d01c
        sta $d01d
        lda #%10
        sta $dd00
        lda #$80                ; screen $6000, bitmap $4000
        sta $d018
        lda #$18
        sta $d016
        lda #$26                ; sound: slow bass and pad through the filter, a soft bell without it
        sta $d405
        lda #$8a
        sta $d406
        lda #$88
        sta $d40c
        lda #$5b
        sta $d40d
        lda #$0a
        sta $d413
        lda #$23
        sta $d417
        lda #15
        sta volgoal
        sta mtick
        sta dark
        lda #$14
        sta cutoff
        sta cutgoal
        lda basslo
        sta bgoal
        sta bnow
        lda basshi
        sta bgoal+1
        sta bnow+1
        lda padlo
        sta pnow
        lda padhi
        sta pnow+1
        ldx #7
        lda #$ff
        sta pos
        sta qrow
        sta rnd
:       sta mel,x
        dex
        bpl :-
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #247
        sta $d012
        lda #1
        sta $d01a
        asl $d019
        jmp init2
dbg:    .byte "DBG!"
sprx:   .byte 88, 112, 136, 160, 184, 208, 232, 0
        .segment "MORE"
init2:  lda #$35                ; from here on the sprites may be written
        sta $01
        lda #0
        tax
:       sta SPR,x
        sta SPR+$100,x
        inx
        bne :-
        lda #$3b
        sta $d011
        lda #$ff
        sta $d015
        lda #$34                ; the network lies under the I/O and the KERNAL as well
        sta $01
        cli
        jsr shades
        jmp story
