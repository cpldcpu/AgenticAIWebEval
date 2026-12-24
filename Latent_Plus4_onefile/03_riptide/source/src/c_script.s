; RIPTIDE: the show. 96 frames per bar. While a part runs, the next one is unpacked; under water it is made into code.
        .include "core.inc"
        .export script
        .import setfx, waitfr, seteff, depack, chunkmode, irqoff, dawn, frame, buildmap, clearmaps, showword, blackrow
        .import e_pic, e_wa, e_wb, e_water, e_tunnel, e_planes, e_pearl, e_whirl, e_roto, e_mirror, e_tower, e_twist, e_last
        .segment "SCRIPT"
.enum                           ; the words in the water, see art/maps.py
W_RIPTIDE
W_SURFACE
W_SKIES
W_PEARL
W_EYES
W_MAEL
W_TWIST
W_MIRROR
.endenum
.macro FLOOD word               ; the water rises; when all is covered, the word
        lda #word
        jsr flood
.endmacro
.macro DRAIN bar, beat
        AT bar, beat
        jsr drain
.endmacro
.macro OWN                      ; a part with its own code
        jsr $6a00
        lda #$03
        ldx #$6a
        jsr setfx
.endmacro
flood:  pha
        lda #0
        sta want
:       lda cut
        bne :-
        sta mapped
        sta wtext
        pla
        jsr showword
        ldx #1
:       stx wtext
        jsr one
        inx
        cpx #11
        bne :-
        rts
drain:  lda #40
drainto: pha
        lda #0
        sta wtext
        pla
        sta want
:       lda cut
        cmp want
        bne :-
        rts
one:    lda fr
:       cmp fr
        beq :-
        rts
picture:                        ; the picture's program and its waves
        DEPACK e_wa
        DEPACK e_wb
        DEPACK e_pic
        jsr PIC
        jmp PIC+3
script: jsr picture
        AT 4,0
        lda #3
        jsr PIC+6
        AT 6,2
        lda #$26
        jsr PIC+9
        jsr PIC+12
        DEPACK e_water
        jsr clearmaps
        lda #0
        sta cut
        sta want
        sta mapped
        sta wtext
        sta wph
        EFFECT frame
        jsr chunkmode
        FLOOD W_RIPTIDE
        DEPACK e_tunnel
        jsr buildmap
        DRAIN 10,0
        DEPACK e_planes
        AT 16,2
        FLOOD W_SKIES
        jsr buildmap
        DRAIN 18,0
        DEPACK e_pearl
        AT 24,2
        FLOOD W_PEARL
        jsr buildmap
        DRAIN 26,0
        AT 32,2
        FLOOD W_EYES
        DEPACK e_roto
        OWN
        DRAIN 34,0
        DEPACK e_mirror
        AT 42,2
        FLOOD W_MIRROR
        jsr buildmap
        DRAIN 44,0
        DEPACK e_whirl
        AT 50,2
        FLOOD W_MAEL
        jsr buildmap
        DRAIN 52,0
        AT 60,2
        FLOOD W_TWIST
        DEPACK e_tower
        DEPACK e_twist
        OWN
        AT 62,0
        lda #34                 ; the tower stands in the sea
        jsr drainto
        AT 72,0
        FLOOD W_SURFACE
        AT 73,0
        ldx #39                 ; the light goes out
:       jsr blackrow
        txa
        lsr
        bcs :+
        jsr one
:       dex
        bpl :--
        jsr irqoff
        lda #63
        sta dawn
        DEPACK e_last
        jsr picture
end:    jmp end
