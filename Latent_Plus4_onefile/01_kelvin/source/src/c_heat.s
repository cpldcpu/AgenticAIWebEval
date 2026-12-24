; KELVIN: the heat. The cells are sorted by the time at which the heat reaches them. For every temperature level there is one
; step per frame: the cells that are now exactly that long behind the front get the colours of this level, all others keep theirs.
        .include "core.inc"
        .export heatset, heatwave
        .exportzp nw, hnum, hmax

        .zeropage
d0:     .res 2
d1:     .res 2
ep:     .res 2
eq:     .res 2
ec:     .res 2
nw:     .res 2                  ; new bitmaps for the cells with a class below 20, high byte 0: none
bp:     .res 2
hnum:   .res 1                  ; levels
hmax:   .res 1                  ; last phase
hpt:    .res 2
hlv:    .res 1

        .segment "CODE2"
; A/X: table of starts (2 x 256), luminances (levels x 64), hues, cells (low, high, class), times. z2/z3: how many cells
heatset:
        sta hs1+1
        sta hs2+1
        sta hs3+1
        stx hs1+2
        stx hs2+2
        inx
        stx hs3+2
        inc hs2+1               ; the entry after this one
        bne :+
        inc hs2+2
:       inx                     ; luminances
        sta hla+1
        stx hla+8
        lda hnum                ; levels * 64
        lsr
        ror
        ror
        and #$c0
        sta z0
        lda hnum
        lsr
        lsr
        sta z1
        lda hla+1
        jsr @add
        sta hca+1
        stx hca+8
        jsr @add
        sta cla+1               ; cells
        stx cla+7
        lda z2
        sta z0
        lda z3
        sta z1
        lda cla+1
        jsr @add
        sta cha+1
        stx cha+7
        jsr @add
        sta cca+1
        stx cca+7
        jsr @add
        sta tha+1
        stx tha+2
        rts
@add:   clc                     ; A/X + z1/z0
        adc z0
        pha
        txa
        adc z1
        tax
        pla
        rts

; the wave whose front is at phase A/X: one step of all levels
heatwave:
        sta hpt
        stx hpt+1
        lda hnum
        sta hlv
hwl:     dec hlv
        bmi hwe
        ldx hlv
        lda hpt
        sec
tha:    sbc $ffff,x
        tay
        lda hpt+1
        sbc #0
        bne hwl
        cpy hmax
        beq :+
        bcs hwl
:       jsr heatstep
        jmp hwl
hwe:   rts

; the cells of phase Y get level X
heatstep:
        txa                     ; row = level * 64
        lsr
        ror
        ror
        and #$c0
        sta z0
        txa
        lsr
        lsr
        sta z1
hs3:    lda $ffff,y             ; first entry
        sta z7
hs1:    lda $ffff,y
        sta z6
hs2:    lda $ffff,y             ; how many
        sec
        sbc z6
        bne :+
        rts
:       sta z8
        lda z6
        clc
cla:    adc #0
        sta ep
        lda z7
        adc #0
        sta ep+1
        lda z6
        clc
cha:    adc #0
        sta eq
        lda z7
        adc #0
        sta eq+1
        lda z6
        clc
cca:    adc #0
        sta ec
        lda z7
        adc #0
        sta ec+1
        lda z0
        clc
hla:    adc #0
        sta hl+1
        lda z1
        adc #0
        sta hl+2
        lda z0
        clc
hca:    adc #0
        sta hc+1
        lda z1
        adc #0
        sta hc+2
        ldy #0
hcell:  lda (ep),y
        sta d0
        sta d1
        lda (eq),y
        sta d0+1
        ora #4
        sta d1+1
        lda (ec),y
        tax
        sty z9
        ldy #0
hl:     lda $ffff,x
        sta (d0),y
hc:     lda $ffff,x
        sta (d1),y
        lda hlv                 ; the front brings the bitmap of the metal
        bne hnext
        lda nw+1
        beq hnext
        cpx #20
        bcs hnext
        lda d0+1                ; bitmap address = (cell - $0800) * 8 + $2000
        and #$03
        sta bp+1
        lda d0
        asl
        rol bp+1
        asl
        rol bp+1
        asl
        rol bp+1
        sta bp
        lda bp+1
        ora #>BMP1
        sta bp+1
        ldy #7
:       lda (nw),y
        sta (bp),y
        dey
        bpl :-
        lda nw
        clc
        adc #8
        sta nw
        bcc hnext
        inc nw+1
hnext:  ldy z9
        iny
        cpy z8
        bne hcell
        rts
