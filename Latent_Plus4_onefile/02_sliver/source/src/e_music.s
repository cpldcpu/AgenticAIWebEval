; SLIVER: the music player. The tune is a recording of the sound registers, 100 times per second, cut into steps of five frames;
; equal steps and equal bars are kept only once. music/song.py makes it. This costs hardly any time, which goes to the solids.
        .include "core.inc"
        .export music, play, musicinit
        .exportzp f12

        .zeropage
pa:     .res 2                  ; the step of voice A: 10 numbers of register values
pb:     .res 2                  ; voice B
pv:     .res 2                  ; 10 volumes
mq:     .res 2
mi:     .res 1                  ; place in the step, 0-9
mrow:   .res 1                  ; step in the bar
mbar:   .res 1
mc:     .res 1
f12:    .res 1                  ; the other bits of $FF12: where the bitmap is

        .segment "CODE2"
musicinit:
        lda #0
        sta mbar
        sta mrow
        sta mi
        sta f12
        rts

music:  ldy mi                  ; first of the two calls per frame: X and Y are free
        cpy #10
        bcs step
        cpy #0
        beq step
        jmp play
step:   ldx mbar
.macro FETCH ord, patl, path, bl, bh, k, to
        .local one, both
        ldy ord,x
        lda patl,y
        sta mq
        lda path,y
        sta mq+1
        ldy mrow
        lda (mq),y
        tay
        cpx #M_SPLIT
        bcc one
        lda bl+k,y
        sta to
        lda bh+k,y
        jmp both
one:    lda bl,y
        sta to
        lda bh,y
both:   sta to+1
.endmacro
        FETCH m_oa, m_pal, m_pah, m_bal, m_bah, M_Ka, pa
        FETCH m_ob, m_pbl, m_pbh, m_bbl, m_bbh, M_Kb, pb
        FETCH m_ov, m_pvl, m_pvh, m_bvl, m_bvh, M_Kv, pv
        lda #0
        sta mi
        inc mrow
        lda mrow
        cmp #16
        bne play
        lda #0
        sta mrow
        inc mbar
        lda mbar
        cmp #SONGEND
        bne play
        lda #SONGLOOP
        sta mbar
play:   txa
        pha
        ldy mi
        lda (pv),y
        sta mc
        lda (pa),y
        tax
        lda m_loa,x
        sta $ff0e
        lda m_hia,x
        and #3
        ora f12
        sta $ff12
        lda m_hia,x
        and #$10
        ora mc
        sta mc
        lda (pb),y
        tax
        lda m_lob,x
        sta $ff0f
        lda m_hib,x
        sta $ff10
        and #$60
        ora mc
        sta $ff11
        inc mi
        pla
        tax
        rts
        .include "../gen/song.inc"
