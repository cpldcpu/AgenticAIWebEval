; ---- the carols: melody, chords, bass and sleigh bells. While the machine is still learning: melody and bass only, and voice 2 clicks
        .code
musinit:ldx #24
        lda #0
:       sta $d400,x
        dex
        bpl :-
        lda #15
        sta $d418
        lda #$08
        sta $d403
        lda #$03
        sta $d40a
        rts
musplay:tax
        lda #0
        sta mon
        stx song
        lda SBEG,x
        sta bar
        lda SFULL,x
        sta full
        lda #255
        sta slot
        lda #3
        sta mtick
        lda #0
        sta nmel
        sta nev
        sta beat
        lda #1
        sta mon
        rts
music:  lda full
        bne mus1
        lda fx                  ; clicks and noise on voice 2
        beq mfx1
        tax
        lda #0
        sta fx
        sta $d40b
        sta $d40d
        lda FXF-1,x
        sta $d408
        lda FXA-1,x
        sta $d40c
        lda FXT-1,x
        sta fxt
        lda FXW-1,x
        sta $d40b
        jmp mus1
mfx1:   lda fxt
        beq mus1
        dec fxt
        bne mus1
        sta $d40b
mus1:   lda mon
        bne :+
        rts
:       dec mtick
        beq mstep
        lda mtick
        cmp #2
        bne msound
        jmp mlook
msound: inc age                 ; vibrato on long notes
        lda age
        cmp #12
        bcc msn1
        ldx mel
        jsr freq
        lda age
        and #7
        cmp #4
        bcc :+
        eor #7
:       asl
        asl
        asl
        adc mq
        sta $d400
        lda mq+1
        adc #0
        sta $d401
msn1:   lda full
        beq msn3
        lda stab                ; the chord: three notes in turn, one per frame
        beq msn3
        dec stab
        ldx arp
        inx
        cpx #3
        bcc :+
        ldx #0
:       stx arp
        lda chord
        asl
        asl
        clc
        adc arp
        tax
        lda CARP,x
        clc
        adc #49
        tax
        jsr freq
        lda mq
        sta $d407
        lda mq+1
        sta $d408
msn3:   rts

mstep:  ldx song
        lda SSPD,x
        sta mtick
        lda slot
        and #3
        bne :+
        inc beat
:       ldx nmel
        beq ms1
        stx mel
        jsr freq
        lda mq
        sta $d400
        lda mq+1
        sta $d401
        lda #0
        sta age
        lda full
        bne :+
        lda #$0a                ; a plain beep
        sta $d405
        lda #$82
        sta $d406
        lda #$08
        bne :++
:       lda #$09
        sta $d405
        lda #$66
        sta $d406
        lda #$04
:       sta $d403
        lda #$41
        sta $d404
ms1:    lda nev
        lsr
        bcc ms2
        ldx chord               ; bass: root, then the fifth
        lda CROOT,x
        ldy slot
        beq :+
        clc
        adc #7
:       clc
        adc #25
        cmp #37
        bcc :+
        sbc #12
:       tax
        jsr freq
        lda mq
        sta $d40e
        lda mq+1
        sta $d40f
        lda #$09
        sta $d413
        lda #$44
        sta $d414
        lda #$21
        sta $d412
ms2:    lda nev
        and #2
        beq ms3
        lda #$d0                ; sleigh bells
        sta $d40f
        lda #$03
        sta $d413
        lda #$02
        sta $d414
        lda #$81
        sta $d412
ms3:    lda nev
        and #4
        beq ms4
        lda #$08
        sta $d40c
        lda #$24
        sta $d40d
        lda #$41
        sta $d40b
        lda #8
        sta stab
ms4:    rts

; two frames ahead: where are we next, and which voices have to be let go
mlook:  ldx song
        inc slot
        lda slot
        cmp SLEN,x
        bcc ml1
        lda #0
        sta slot
        inc bar
        lda bar
        cmp SEND,x
        bcc ml1
        lda SBEG,x
        sta bar
ml1:    cmp #$ff
        ldx bar
        lda OCHO,x
        sta chord
        lda OBAR,x
        sta mq
        lda #0
        asl mq
        rol
        asl mq
        rol
        asl mq
        rol
        clc
        adc #>MBARS
        sta mq+1
        lda mq
        clc
        adc #<MBARS
        sta mq
        bcc :+
        inc mq+1
:       ldy slot
        lda (mq),y
        sta nmel
        beq :+
        lda #0
        sta $d405
        sta $d406
        lda #$40
        sta $d404
:       lda full
        asl
        asl
        asl
        ora slot
        tax
        lda EVENT,x
        sta nev
        and #3
        beq :+
        lda #0
        sta $d413
        sta $d414
        lda #$20
        sta $d412
:       lda nev
        and #4
        beq :+
        lda #0
        sta $d40c
        sta $d40d
        lda #$40
        sta $d40b
:       jmp msound
; note X (1 + semitones from C0) -> mq
freq:   dex
        txa
        ldy #$ff
        sec
:       iny
        sbc #12
        bcs :-
        adc #12
        tax
        lda FREQL,x
        sta mq
        lda FREQH,x
        sta mq+1
        tya
        eor #$ff
        clc
        adc #7                  ; 6 - octave
        beq :++
        tay
:       lsr mq+1
        ror mq
        dey
        bne :-
:       rts
EVENT:  .byte 1,0,0,0,1,0,0,0, 1,0,6,2,1,0,6,2
FXF:    .byte $30,$38,$f0,$c0,$90,$60,$38,$18
FXW:    .byte $81,$41,$81,$81,$81,$81,$81,$81
FXA:    .byte $01,$02,$06,$06,$06,$06,$06,$06
FXT:    .byte 2,2,4,4,4,4,4,4
