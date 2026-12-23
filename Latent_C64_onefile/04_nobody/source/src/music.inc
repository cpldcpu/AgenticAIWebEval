; The sound of a face: bass, pad and a melody of 8 notes are taken from its 32 numbers. When the face melts, the sound does
        .segment "GAP"
sound:  lda zcur                ; which of the 8 basses
        lsr
        lsr
        lsr
        lsr
        and #7
        tax
        lda basslo,x
        sta bgoal
        lda basshi,x
        sta bgoal+1
        txa
        asl
        ldy zcur+1
        bpl :+
        ora #1
:       tax
        lda padlo,x
        sta pgoal
        lda padhi,x
        sta pgoal+1
        ldx #7
snote:  lda zcur+16,x           ; a rest?
        bmi :+
        cmp #30
        lda #$ff
        bcs sput
:       lda zcur+8,x            ; -128 to 127 -> 0 to 15, most of them in the middle
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
        clc
        adc #7                  ; -8 to 7 -> -1 to 14
        bpl sput
        lda #0
sput:   sta mnew,x
        dex
        bpl snote
        rts

; once per frame
music:  ldx #0
        jsr slide
        ldx #4
        jsr slide
        lda bnow
        sta $d400
        lda bnow+1
        sta $d401
        lda pnow
        sta $d407
        lda pnow+1
        sta $d408
        lda frame               ; pulse widths breathe
        bpl :+
        eor #$ff
:       sta mt
        asl
        asl
        asl
        sta $d402
        lda mt
        lsr
        lsr
        lsr
        lsr
        lsr
        clc
        adc #4
        sta $d403
        lda frame+1
        lsr
        lda frame
        ror
        bpl :+
        eor #$ff
:       sta mt
        asl
        asl
        sta $d409
        lda mt
        lsr
        lsr
        lsr
        lsr
        lsr
        adc #2
        sta $d40a
        lda frame               ; the filter opens while a face melts
        and #3
        bne mfilt
        lda cutoff
        cmp cutgoal
        beq mfilt
        bcs :+
        inc cutoff
        bne mfilt
:       dec cutoff
mfilt:  lda mt
        lsr
        lsr
        clc
        adc cutoff
        sta $d416
        lda vol
        cmp volgoal
        beq :+
        lda frame
        and #7
        bne :+
        inc vol
:       lda vol
        ora #$10
        sta $d418
        ldx mpart               ; which voices play
        lda mgateb,x
        sta $d404
        lda mgatep,x
        sta $d40b
        cpx #2
        bne mend
        dec mtick
        bne mend
        lda #15
        sta mtick
        inc mpos
        lda mpos
        and #7
        tax
        ldy mel,x
        bmi mend
        lda #$10
        sta $d412
        lda mello,y
        sta $d40e
        lda melhi,y
        sta $d40f
        lda #$11
        sta $d412
mend:   rts
mgateb: .byte $40, $41, $41
mgatep: .byte $40, $40, $41
        .segment "HI"
slide:  sec                     ; note X walks 1/32 of the way that is left
        lda bgoal,x
        sbc bnow,x
        sta mt
        lda bgoal+1,x
        sbc bnow+1,x
        ldy #5
:       cmp #$80
        ror
        ror mt
        dey
        bne :-
        tay
        ora mt
        bne :+
        lda bgoal,x
        sta bnow,x
        lda bgoal+1,x
        sta bnow+1,x
        rts
:       lda mt
        clc
        adc bnow,x
        sta bnow,x
        tya
        adc bnow+1,x
        sta bnow+1,x
        rts
        .code
