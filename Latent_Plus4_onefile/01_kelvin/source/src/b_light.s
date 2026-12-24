; KELVIN: the light. The bitmap of a plate never changes: it only says which of its cell's two colours a pixel has. Each colour
; follows one of 32 curves, and 960 luminance bytes are written per frame. The curves are answers to a light that walks around
; the plate, or to a fireball, or to a flow.
        .include "core.inc"
        .export light, reveal, plateon, plateoff
        .exportzp lpos, lspd, lfade, lnum, revp, revm, revd

LO      = $0480                 ; brightness of the 32 curves now, for the first colour and for the second
HI      = $04a0
LUT     = $0700                 ; luminance byte per class

        .zeropage
lpos:   .res 2                  ; place on the curves, 8.8
lspd:   .res 2                  ; and how far it moves per frame
lfade:  .res 1                  ; 0 = full light, 7 = none
lnum:   .res 1                  ; highest class
lp:     .res 2
lq:     .res 2
revp:   .res 1                  ; cells with a time below this one have changed over
revm:   .res 1                  ; $FF: they appear, 0: they vanish
revk:   .res 1
revd:   .res 1                  ; how fast, 1 = slow
lpar:   .res 1

        .code
light:  lda lpos
        clc
        adc lspd
        sta lpos
        lda lpos+1
        adc lspd+1
        sta lpos+1
        jsr lrow
        sta lp
        sty lp+1
        lda lpos+1
        clc
        adc #8
        jsr lrow
        sta lq
        sty lq+1
        lda lpos+1
        and #7
        sta z0
        ldy #31
lcen:   lda lthr,y              ; the curves go to the next step one after the other, not all in the same frame
        cmp z0
        lda (lq),y
        bcc :+
        lda (lp),y
:       sec
        sbc lfade
        bcs :+
        lda #0
:       sta HI,y
        asl
        asl
        asl
        asl
        sta LO,y
        dey
        bpl lcen
        lda lpar                ; half of the classes per frame: nobody sees that the others are 1/50 second late
        eor #1
        sta lpar
        eor lnum
        and #1
        eor lnum
        cmp lnum
        beq @cl0
        bcc @cl0
        sbc #2
@cl0:   tax
@cl:    ldy P_PR,x
        lda LO,y
        ldy P_PR+256,x
        ora HI,y
        sta LUT,x
        txa
        sec
        sbc #2
        tax
        bcs @cl
        .repeat 3, P
        .scope
        ldx #79
loop:   .repeat 4, I
        ldy P_CL+P*320+I*80,x
        lda LUT,y
        sta COLOUR+P*320+I*80,x
        .endrepeat
        dex
        bpl loop
        .endscope
        .endrepeat
        rts
lrow:   and #$f8                ; step 0-31 -> address of its 32 values
        sta z1
        lda #0
        asl z1
        rol
        asl z1
        rol
        tay
        lda z1
        clc
        adc #<P_LI
        pha
        tya
        adc #>P_LI
        tay
        pla
        rts
lthr:   .byte 0,4,2,6,1,5,3,7,0,4,2,6,1,5,3,7,0,4,2,6,1,5,3,7,0,4,2,6,1,5,3,7

; every 16th cell every other frame: the hue is what makes a cell visible, hue 0 is black
reveal: lda revp
        beq @done               ; 0 = nothing to do
        lda fr                  ; the thermometer has the odd frames
        lsr
        bcs @done
        ldx revk
        inx
        txa
        and #15
        sta revk
        tax
@l:     .repeat 4, I
        lda P_PH+I*240,x
        cmp revp
        bcs :+
        lda P_HU+I*240,x
        and revm
        sta HUES+I*240,x
:
        .endrepeat
        txa
        clc
        adc #16
        tax
        cpx #240
        bcc @l
        lda revp                ; up to 212, then wait for the last cells
        clc
        cmp #212
        bcs :+
        adc revd
        .byte $2c
:       adc #0                  ; the carry is set: one on
        cmp #230
        bcc :+
        lda #0
:       sta revp
@done:  rts
plateon:
        lda #$ff
        .byte $2c
plateoff:
        lda #0
        sei
        sta revm
        lda #1
        sta revp
        cli
        rts
