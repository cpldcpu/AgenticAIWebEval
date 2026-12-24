; ---- the tune: bars of 12 triplets, one side of the pillar = one bar. The key belongs to the room one stands in
; called once per frame from the interrupt below the picture
        .segment "MUSIC"
music:  lda msec
        cmp mcur                ; the story asks for another part
        bne :+
        cmp #$ff
        bne mrun
        jmp mvol
:       sta mcur
        tay
        ldx #2
        cmp #$ff
        bne :++
:       ldy SIDV,x              ; none: let the notes die away
        lda #$10
        sta $d404,y
        dex
        bpl :-
        jmp mvol
:       lda #0
        sta mbar,x
        sta mslot,x
        sta mdel,x
        sta mnew,x
        lda #$ff
        sta mleft,x
        dex
        bpl :-
        lda SECDEL,y
        sta mdel+1
        lda SECI1,y
        sta mins
        lda SECI2,y
        sta mins+1
        lda SECI3,y
        sta mins+2
        lda SECSPD,y
        sta mspd
        lda SECCUT,y
        sta cutgoal
        lda #0
        sta mshep
        lda #8                  ; a little later than the eyes: the picture needs its time too
        sta mtick
mrun:   dec mtick
        bne :+
        jmp mplay
:       lda mtick
        cmp #2
        bne :+
        jmp mfetch
:       clc                     ; two frames after the beginning: bells fall to their pitch, clicks become a tone
        adc #2
        cmp mspd
        bne mvol
        ldx #2
mfx:    lda mfresh,x
        beq :+
        lda #0
        sta mfresh,x
        ldy mins,x
        lda IFX,y
        beq :+
        lda mnote,x
        jsr pitch
        ldy mins,x
        lda IWA,y
        ora #1
        jsr wave
:       dex
        bpl mfx
mvol:   lda mtick2              ; volume and filter glide; the pulse width breathes
        clc
        adc #1
        sta mtick2
        and #3
        bne :++
        lda vol
        cmp volgoal
        beq :++
        bcs :+
        inc vol
        bne :++
:       dec vol
:       lda mtick2
        and #1
        bne :++
        lda cutoff
        cmp cutgoal
        beq :++
        bcs :+
        inc cutoff
        bne :++
:       dec cutoff
:       lda cutoff
        sta $d416
        lda vol
        ora #$10
        sta $d418
        lda mtick2
        bpl :+
        eor #$ff
:       lsr
        lsr
        lsr
        clc
        adc #2
        tay
        lda mtick2
        asl
        asl
        asl
        asl
        sta $d409
        lda PWT,y
        sta $d40a
        rts
PWT:    .byte 2,2,3,3,3,4,4,4,5,5,5,6,6,6,7,7,7,7

; two frames before a new note its voice is silenced (the envelopes of the SID need that)
mfetch: ldy mcur
        lda SECFLAG,y
        and #SHEP
        beq :+
        lda mshep               ; the endless scale: a note every second triplet
        lsr
        bcs mvol
        ldx #2
        stx mnew
        stx mnew+1
        stx mnew+2
        bcc msil
:       ldx #2
mf1:    lda #0
        sta mnew,x
        lda mdel,x
        beq :+
        dec mdel,x
        jmp mf3
:       lda mleft,x             ; $ff: no end in sight
        bmi :+
        beq mf3
        dec mleft,x
:       ldy mcur
        lda SECBEG,y
        clc
        adc mbar,x
        asl
        asl
        tay
        lda ORDER+3,y
        sta mtr,x
        stx mt
        tya
        clc
        adc mt
        tay
        lda ORDER,y
        asl
        asl
        sta mt                  ; bar * 12 + triplet
        asl
        clc
        adc mt
        bcc :+
        ldy #>BARS+1
        .byte $2c
:       ldy #>BARS
        sty mp+1
        clc
        adc #<BARS
        sta mp
        bcc :+
        inc mp+1
:       ldy mslot,x
        lda (mp),y
        sta mnew,x
        iny
        cpy #12
        bcc :++
        ldy mcur
        inc mbar,x
        lda mbar,x
        cmp SECLEN,y
        bcc :+
        lda SECLOOP,y
        sta mbar,x
:       ldy #0
:       tya
        sta mslot,x
mf3:    dex
        bpl mf1
        ldx #2
msil:   lda mnew,x
        beq :+
        ldy SIDV,x
        lda #0
        sta $d405,y
        sta $d406,y
        ldy mins,x
        lda IWA,y
        and #$fe
        jsr wave
:       dex
        bpl msil
        jmp mvol

mplay:  lda mspd
        sta mtick
        ldy mcur
        lda SECFLAG,y
        sta mflag
        and #SHEP
        beq mp0
        inc mshep
        lda mshep
        lsr
        bcc :+
        jmp mvol
:       cmp #12
        bcc :+
        lda #0
        sta mshep
:       sta mt                  ; twelve semitones; the three voices are octaves apart, the outer ones faint
        ldx #2
mshp:   lda mt
        clc
        adc OCT,x
        tay
        lda BELL,y
        sta mbell
        tya
        clc
        adc #2+45               ; from A3
        sta mnote,x
        jsr pitch
        ldy SIDV,x
        lda #$30
        sta $d405,y
        lda mbell
        sta $d406,y
        lda #$11
        jsr wave
        dex
        bpl mshp
        jmp mvol
mp0:    ldx #2
mp1:    lda mnew,x
        cmp #2                  ; nothing, or silence: that is already done
        bcs :+
        jmp mp3
:        tay
        lda mflag
        and #MAJOR
        beq :++
        tya                     ; C, F and G become C sharp, F sharp and G sharp: A minor becomes A major
        sec
        sbc #2
:       sbc #12
        bcs :-
        adc #12
        stx mt
        tax
        lda SHARP,x
        ldx mt
        sty mt+1
        clc
        adc mt+1
        tay
:       tya
        clc
        adc mtr,x
        tay
        lda mflag
        lsr
        bcc :+
        stx mt
        tya
        ldy roomnow
        clc
        cpx #2
        beq mpb
        adc KEY,y
        tay
        jmp :+
mpb:    clc
        adc KEYB,y
        tay
:       tya
        sta mnote,x
        sta mfresh,x
        ldy mins,x
        lda IFX,y
        lsr                     ; a bell begins an octave higher
        lda mnote,x
        bcc :+
        adc #11
:       jsr pitch
        ldy mins,x
        lda IAD,y
        pha
        lda ISR,y
        ldy SIDV,x
        sta $d406,y
        pla
        sta $d405,y
        ldy mins,x
        lda IFX,y
        and #2
        beq :+
        lda #$81                ; a step
        bne :++
:       lda IWA,y
        ora #1
:       jsr wave
mp3:    dex
        bmi :+
        jmp mp1
:       jmp mvol
wave:   ldy SIDV,x
        sta $d404,y
        rts
; note A (2 + semitones from C0) -> frequency of voice X
pitch:  sec
        sbc #2
        ldy #$ff
:       iny
        sec
        sbc #12
        bcs :-
        adc #12
        sty mt+1                ; octave
        tay
        lda FREQL,y
        sta mp
        lda FREQH,y
        sta mp+1
        lda #6
        sec
        sbc mt+1
        beq :+++
        bcs :+
        asl mp                  ; octave 7
        rol mp+1
        bcc :+++
:       tay
:       lsr mp+1
        ror mp
        dey
        bne :-
:       ldy SIDV,x
        lda mp
        sta $d400,y
        lda mp+1
        sta $d401,y
        rts
SIDV:   .byte 0,7,14
OCT:    .byte 0,12,24
SHARP:  .byte 1,0,0,0,0,1,0,1,0,0,0,0
KEY:    .byte 0,3,9,6           ; by the quarter of the map: the rooms in the order of the walk are 0, 1, 3, 2
KEYB:   .byte 0,3,<-3,<-6
; the echo stops as many triplets later as it came later
mstop:  lda #0
        sta mleft
        sta mleft+2
        ldy mcur
        lda SECDEL,y
        sta mleft+1
        rts
ROOM = 1
MAJOR = 2
SHEP = 4
