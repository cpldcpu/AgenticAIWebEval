; ---- scenes: map, three textures, four palettes (by the quarter of the map), where the camera stands
        .segment "MORE"
scene:  ldx #1                  ; everything is dark now: no row interrupts, so the memory under the I/O can be read
        stx loading
        stx $dc0d
        asl
        asl
        asl
        asl
        tay
        ldx #0
:       lda SCENES,y
        sta $0100,x             ; (the bottom of the stack is free)
        iny
        inx
        cpx #12
        bne :-
        lda $0100
        clc
        adc #>MAPS
        sta from+1
        lda #0
        sta from
        tay
:       lda (from),y
        sta MAP,y
        iny
        bne :-
        ldx #79
:       lda JUMP0,x
        sta JUMP,x
        dex
        bpl :-
        ldx #3
:       lda $0104,x
        sta palq,x
        dex
        bpl :-
        lda $0108
        sta px
        lda $0109
        sta px+1
        lda $010a
        sta py
        lda $010b
        and #15
        sta py+1
        lda $010b
        lsr
        lsr
        lsr
        lsr
        sta quad
        sta pa+1
        lda #0
        sta pa
        ldx #2
sctex:  lda $0101,x
        cmp texnow,x
        beq scnext
        sta texnow,x
        tay
        txa
        pha
        tya
        bmi :+
        jsr texture
        jmp :++
:       jsr buildfig            ; no third texture: the figure needs the space
:       pla
        tax
scnext: dex
        bpl sctex
        lda frame
        sta lastf
        lda #0
        sta loading
        rts
PICPG:  .byte >PICS, >PICS+2, >PICS+4, >PICS+6, >PICS2, >PICS2+2, >PICS3

; texture X from the 512 bytes of picture A (0-15, two in a byte, columns): 4 depths of fog, 64 half columns of two shades each
texture:ldy #$ff
        cmp #EXITPIC            ; the way out shines through any distance
        bne :+
        iny
:       sty fogmask
        tay
        lda PICPG,y
        sta from+1
        lda #0
        sta from
        sta to
        txa
        asl
        asl
        asl
        asl
        asl
        clc
        adc #>TEX
        sta to+1
        lda #0
        sta uc
        ldx #0
        jsr expand              ; column 0 -> BB
tcol:   ldx #31                 ; even half column: the same column twice
:       lda BB,x
        sta BA,x
        dex
        bpl :-
        jsr foggy
        lda uc                  ; odd: this column and the next
        clc
        adc #1
        and #63
        lsr
        clc
        adc #0
        and #31
        jsr expand
        jsr foggy
        lda uc
        cmp #64
        bne tcol
        rts
expand: ldy #0                  ; column A -> BB
        sty t
        asl
        asl
        asl
        asl
        rol t
        sta tp
        lda t
        clc
        adc from+1
        sta tp+1
        ldx #0
        dec $01                 ; $34: RAM everywhere
:       lda (tp),y
        pha
        lsr
        lsr
        lsr
        lsr
        sta BB,x
        pla
        and #15
        sta BB+1,x
        inx
        inx
        iny
        cpy #16
        bne :-
        inc $01
        rts
foggy:  lda #0                  ; half column uc in four depths
        sta fog
        lda to+1
        pha
fg1:    lda fog
        and fogmask
        asl
        asl
        asl
        asl
        clc
        adc #<FOGH
        sta fgh+1
        lda fog
        and fogmask
        asl
        asl
        asl
        asl
        clc
        adc #<FOGL
        sta fgl+1
        ldy #31
fg2:    ldx BA,y
fgh:    lda FOGH,x
        ldx BB,y
fgl:    ora FOGL,x
        sta (to),y
        dey
        bpl fg2
        lda to+1
        clc
        adc #8
        sta to+1
        inc fog
        lda fog
        cmp #4
        bne fg1
        pla
        sta to+1
        lda to
        clc
        adc #32
        sta to
        bcc :+
        inc to+1
:       inc uc
        rts

; ---- the light. Called right after a new picture was switched on, so the beam is below the picture
palette:lda dimtick             ; every second picture one step brighter or darker
        eor #1
        sta dimtick
        bne :++
        lda dim
        cmp dimgoal
        beq :++
        bcs :+
        inc dim
        jmp :++
:       dec dim
:       lda py+1                ; which quarter of the map
        lsr
        lsr
        and #2
        sta t
        lda px+1
        lsr
        lsr
        lsr
        ora t
        sta roomnow
        tax
        lda palq,x
        cmp palnow
        bne :+
        ldx dim
        cpx dimnow
        bne :+
        rts
:       sta palnow
        tax
        lda PALL,x
        sta tp
        lda PALH,x
        sta tp+1
        lda dim
        sta dimnow
        asl
        asl
        asl
        asl
        clc
        adc #<DIMT
        sta pdim+1
        ldy #53
:       lda (tp),y
        tax
pdim:   lda DIMT,x
        sta COLX,y
        dey
        bpl :-
        lda COLX+52
        sta $d023
        lda COLX+53
        cmp litnow
        beq :++
        sta litnow
        ora #8
        ldx #36                 ; colour RAM: 25 rows, column by column
:       .repeat 25, i
        sta $d800+i*40,x
        .endrepeat
        dex
        cpx #2
        bne :-
:       rts
