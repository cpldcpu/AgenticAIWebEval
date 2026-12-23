; ---- forgetting: nothing here knows the picture. It only writes zeros
; items: 0 time | 1 address, length | 2 speed for tiles | 3 speed for places | 4 voice, stream | 5 pause | 6 no sprites | 7 everything | 8 cold start | 9 place on the map | 10 address, value
forget: lda tfrac               ; tiles that get lost by themselves, in random order
        clc
        adc tlo
        sta tfrac
        lda thi
        adc #0
        beq notile
        sta fn
ftile:  lsr trnd+1
        ror trnd
        bcc :+
        lda trnd+1
        eor #$05
        sta trnd+1
:       lda trnd+1
        sta fp+1
        lda trnd
        .repeat 3
        asl
        rol fp+1
        .endrepeat
        sta fp
        cmp #<TLOW              ; tiles lie in two places
        lda fp+1
        sbc #>TLOW
        bcs :+
        lda fp
        adc #<TILE0
        sta fp
        lda fp+1
        adc #>TILE0
        jmp fgo
:       lda fp
        cmp #<TALL
        lda fp+1
        sbc #>TALL
        bcs fskip
        lda fp
        sec
        sbc #<TLOW
        sta fp
        lda fp+1
        sbc #>TLOW
        clc
        adc #$80
fgo:    sta fp+1
        ldy #7
        lda #0
:       sta (fp),y
        dey
        bpl :-
fskip:  dec fn
        bne ftile
notile: lda mfrac               ; places on the map
        clc
        adc mlo
        sta mfrac
        lda mhi
        adc #0
        beq nomap
        sta fn
fmap:   lsr mrnd+1
        ror mrnd
        bcc :+
        lda mrnd+1
        eor #$0e
        sta mrnd+1
        lda mrnd
        eor #$08
        sta mrnd
:       lda mrnd
        cmp #<3360
        lda mrnd+1
        sbc #>3360
        bcs mskip
        lda mrnd
        adc #<MAPS
        sta fp
        lda mrnd+1
        adc #>MAPS
        sta fp+1
        jsr fthree
mskip:  dec fn
        bne fmap
        beq nomap
fthree: ldy #0
        ldx #3
:       lda #0
        sta (fp),y
        lda fp
        clc
        adc #<3360
        sta fp
        lda fp+1
        adc #>3360
        sta fp+1
        dex
        bne :-
        rts
nomap:  lda swp                 ; the last sweep: a page per frame
        beq noswp
        cmp #$a0
        beq noswp
        sta fsw+2
        lda #0
        tax
fsw:    sta $ff00,x
        inx
        bne fsw
        inc swp
noswp:  lda epause
        beq :+
        dec epause
        rts
:       lda #6                  ; not more than so many per frame
        sta fn
fnext:  ldy #0
        lda (evp),y
        asl
        tax
        lda evtab+1,x
        pha
        lda evtab,x
        pha
        iny
        lda (evp),y
        rts
evtab:  .word ftime-1, fzero-1, ftrate-1, fmrate-1, fvoice-1, fpause-1, fspr-1, fall-1, cold-1, fplace-1, fpoke-1
ftime:  lda frame               ; has the time come?
        cmp (evp),y
        iny
        lda frame+1
        sbc (evp),y
        bcc fwait
        lda #3
fdone:  clc
        adc evp
        sta evp
        bcc :+
        inc evp+1
:       dec fn
        bne fnext
fwait:  rts
fzero:  sta fz+1
        iny
        lda (evp),y
        sta fz+2
        iny
        lda (evp),y
        tax
        lda #0
        dex
fz:     sta $ffff,x
        dex
        cpx #$ff
        bne fz
        lda #4
        bne fdone
ftrate: sta tlo
        iny
        lda (evp),y
        sta thi
        lda #3
        bne fdone
fmrate: sta mlo
        iny
        lda (evp),y
        sta mhi
        lda #3
        bne fdone
fvoice: tax
        iny
        lda (evp),y
        tay
        jsr voiceset
        lda #3
        bne fdone
fplace: sta fp
        iny
        lda (evp),y
        sta fp+1
        jsr fthree
        lda #3
        jmp fdone
fpoke:  sta fp
        iny
        lda (evp),y
        sta fp+1
        iny
        lda (evp),y
        ldy #0
        sta (fp),y
        lda #4
        jmp fdone
fpause: sta epause
        lda #1
        sta fn
        lda #2
        jmp fdone
fspr:   lda #0
        sta nospr
        sta $d015
        lda #1
        jmp fdone
fall:   lda #8
        sta swp
        lda #1
        jmp fdone

