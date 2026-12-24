; KELVIN: the music player. Two voices, called once per frame. Everything that is heard is a matter of what the two pitch
; registers do from frame to frame: chords are played one note after the other, the kick is a falling tone.
        .include "core.inc"
        .export music, musicinit, mfade
        .exportzp drum

        .zeropage
mtick:  .res 1                  ; frame in the step, 0-5
mrow:   .res 1                  ; step in the bar, 0-15
mbar:   .res 1
mnote:  .res 2                  ; both voices: note, instrument, place in the instrument
mins:   .res 2
mpos:   .res 2
mage:   .res 2
mt:     .res 2                  ; transposition of this bar
mpt:    .res 2
drum:   .res 1                  ; the drum that sounds, and its frame
dage:   .res 1
mfade:  .res 1
mlo:    .res 2
mhi:    .res 2
mctl:   .res 1

        .segment "CODE2"
musicinit:
        lda #0
        sta mbar
        sta mrow
        sta mtick
        sta drum
        sta mfade
        lda #$ff
        sta mnote
        sta mnote+1
        rts

music:  lda mtick
        bne @play
        ldx mbar                ; a new step: both voices, then the drum
        lda s_ap,x
        tay
        lda pat_l,y
        sta mpt
        lda pat_h,y
        sta mpt+1
        ldy mrow
        lda (mpt),y
        beq @b
        bmi @offa
        clc
        adc s_at,x
        sbc #0                  ; notes are stored one up
        sta mnote
        ldy s_ai,x
        sty mins
        lda ins_s,y
        sta mpos
        lda #0
        sta mage
        beq @b
@offa:  sta mnote
@b:     lda s_bp,x
        tay
        lda pat_l,y
        sta mpt
        lda pat_h,y
        sta mpt+1
        ldy mrow
        lda (mpt),y
        beq @d
        bmi @offb
        clc
        adc s_bt,x
        sbc #0
        sta mnote+1
        ldy s_bi,x
        sty mins+1
        lda ins_s,y
        sta mpos+1
        lda #0
        sta mage+1
        beq @d
@offb:  sta mnote+1
@d:     lda s_d,x
        tay
        lda drm_l,y
        sta mpt
        lda drm_h,y
        sta mpt+1
        ldy mrow
        lda (mpt),y
        beq @play
        sta drum
        lda #0
        sta dage
@play:  lda #0
        sta mctl
        ldx #1
@v:     ldy mnote,x             ; pitch of the voice: note + the instrument's step for this frame
        bmi @quiet
        lda mpos,x
        tay
        lda ins_d,y
        cmp #$80
        beq @next
        clc
        adc mnote,x
        tay
        lda frq_l,y
        sta mlo,x
        lda frq_h,y
        sta mhi,x
        lda mctl
        ora onbit,x
        sta mctl
        lda mins,x
        cmp #LEADINS
        bne @next
        lda mage,x              ; the lead trembles after a while
        cmp #14
        bcc @next
        and #7
        tay
        lda vib,y
        bmi @down
        clc
        adc mlo,x
        sta mlo,x
        bcc @next
        inc mhi,x
        bne @next
@down:  clc
        adc mlo,x
        sta mlo,x
        bcs @next
        dec mhi,x
@next:  inc mage,x
        ldy mins,x
        inc mpos,x
        lda mpos,x
        cmp ins_e,y
        bcc @quiet
        lda ins_l,y
        sta mpos,x
@quiet: dex
        bpl @v
        ldx drum                ; drums take a voice for some frames
        beq @out
        lda dage
        cmp dlen-1,x
        bcc :+
        lda #0
        sta drum
        beq @out
:       clc
        adc doff-1,x
        tay
        inc dage
        cpx #1
        beq @kick
        lda dr_l,y
        sta mlo+1
        lda dr_h,y
        and #3
        sta mhi+1
        lda mctl
        and #$9f
        cpx #5                  ; anvil and tom are tones, the others noise
        bcs :+
        ora #$40
        .byte $2c
:       ora #$20
        sta mctl
        bne @out
@kick:  lda dr_l,y
        sta mlo
        lda dr_h,y
        and #3
        sta mhi
        lda mctl
        ora #$10
        ldx dage
        cpx #2
        bcs :+
        and #$9f                ; one frame of noise as the stick
        ora #$40
        ldx #<960
        stx mlo+1
        ldx #>960
        stx mhi+1
:       sta mctl
@out:   ldx mbar                ; volume: louder at the start of a note
        lda s_v,x
        sec
        sbc mfade
        bcs :+
        lda #0
:       ldy mage
        cpy #7
        bcc :+
        cmp #6
        bcc :+
        sbc #1
:       ora mctl
        tay
        lda mlo
        sta $ff0e
        lda mhi
        and #3
        ora #$08                ; bitmap at $2000, from RAM
        sta $ff12
        lda mlo+1
        sta $ff0f
        lda mhi+1
        and #3
        sta $ff10
        sty $ff11
        inc mtick
        lda mtick
        cmp #6
        bne @r
        lda #0
        sta mtick
        inc mrow
        lda mrow
        cmp #16
        bne @r
        lda #0
        sta mrow
        inc mbar
        lda mbar
        cmp #SONGEND
        bne @r
        lda #SONGLOOP
        sta mbar
@r:     rts
onbit:  .byte $10,$20
vib:    .byte 0,1,1,0,0,<-1,<-1,0
; drums: kick, snare, hat, open hat, anvil, tom: length, first entry, register values
dlen:   .byte 7,9,2,6,9,6
doff:   .byte 0,7,16,18,24,33
dr_l:   .lobytes 780,600,420,260,120,20,0
        .lobytes 940,900,980,960,970,950,960,940,950
        .lobytes 1016,1012
        .lobytes 1016,1010,1014,1008,1012,1006
        .lobytes 978,953,978,953,978,953,978,953,978
        .lobytes 640,560,480,400,330,270
dr_h:   .hibytes 780,600,420,260,120,20,0
        .hibytes 940,900,980,960,970,950,960,940,950
        .hibytes 1016,1012
        .hibytes 1016,1010,1014,1008,1012,1006
        .hibytes 978,953,978,953,978,953,978,953,978
        .hibytes 640,560,480,400,330,270
        .include "../gen/song.inc"
