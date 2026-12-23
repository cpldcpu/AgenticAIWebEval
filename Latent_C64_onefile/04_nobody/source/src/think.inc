; The network. In: 32 numbers (zcur). Out: 208 sums (al, ah), one for each picture patch
; ---- layer 1: 96 sums of 32 products. a*b/8 = SQ[a+b] - SQ[a-b]
layer1: ldx #95
:       lda B1lo,x
        sta ul,x
        lda B1hi,x
        sta uh,x
        dex
        bpl :-
        lda #<W1
        sta l1w+1
        lda #>W1
        sta l1w+2
        lda #0
        sta j
l1z:    ldx j
        lda zcur,x
        clc
        adc #128                ; index of a+b: weight + 128 + (z + 128)
        sta m1+1
        sta m3+1
        lda #>SQ
        sta m1+2
        lda #>SQ+2
        sta m3+2
        lda #0                  ; index of a-b: weight + 128 + (128 - z)
        sec
        sbc zcur,x
        clc
        adc #128
        sta m2+1
        sta m4+1
        lda #>SQ
        sta m2+2
        lda #>SQ+2
        sta m4+2
        lda zcur,x
        cmp #$80
        bne :+                  ; z = -128: 128 - z = 256
        inc m2+2
        inc m4+2
:       ldx #95
l1w:    ldy W1,x
        lda ul,x
        clc
m1:     adc SQ,y
        sta ul,x
        lda uh,x
m3:     adc SQ+512,y
        sta uh,x
        lda ul,x
        sec
m2:     sbc SQ,y
        sta ul,x
        lda uh,x
m4:     sbc SQ+512,y
        sta uh,x
        dex
        bpl l1w
        lda l1w+1
        clc
        adc #96
        sta l1w+1
        bcc :+
        inc l1w+2
:       inc j
        lda j
        cmp #32
        beq :+
        jmp l1z
:
        ldx #95
:       lda ul,x
        sta lx
        lda uh,x
        sta ly
        lda G1lo,x
        sta p
        lda G1hi,x
        sta p+1
        jsr level
        sta hl,x
        dex
        bpl :-
        rts

; number in lx/ly, logarithm of the gain in p -> level in A. Keeps X
level:  lda ly
        bmi lzero
        beq lsmall
        cmp #16
        bcs lbig
        lsr                     ; 256-4095: by 16
        ror lx
        lsr
        ror lx
        lsr
        ror lx
        lsr
        ror lx
        ldy lx
        lda #L16
        bne ladd
lbig:   tay                     ; by 256
        lda #<(2*L16)
        clc
        adc p
        sta p
        lda p+1
        adc #>(2*L16)
        sta p+1
        jmp ltab
ladd:   clc
        adc p
        sta p
        bcc ltab
        inc p+1
ltab:   lda LOGLO,y
        clc
        adc p
        sta t
        lda LOGHI,y
        adc p+1
        bmi lzero
        bne lmax
        ldy t
        lda LVT,y
        rts
lmax:   lda #15
        rts
lzero:  lda #0
        rts
lsmall: ldy lx
        beq lzero
        bne ltab

; ---- layer 2: 207 sums over the active ones of 96. All products of one level come from one table (with 128 added)
layer2: ldx #0
:       lda B2lo,x
        sta al,x
        lda B2hi,x
        sta ah,x
        inx
        cpx #208
        bne :-
        lda #0
        sta nact
        lda #1
        sta lv
l2lev:  ldx #95
        lda lv
:       cmp hl,x
        beq l2some
        dex
        bpl :-
        jmp l2next
l2some: jsr table
        ldx #95
l2row:  lda hl,x
        cmp lv
        bne l2skip
        stx j
        inc nact
        lda w2lo,x
        sta l2w+1
        lda w2hi,x
        sta l2w+2
        ldy #103
l2w:    ldx W2,y
        lda al,y
        clc
        adc TMP,x
        sta al,y
        bcc :+
        lda ah,y
        adc #0
        sta ah,y
:       lda al+104,y
        clc
        adc TMP+256,x
        sta al+104,y
        bcc :+
        lda ah+104,y
        adc #0
        sta ah+104,y
:       dey
        bpl l2w
        ldx j
l2skip: dex
        bpl l2row
l2next: inc lv
        lda lv
        cmp #16
        bne l2lev
        lda nact                ; take the added 128s away again
        lsr
        sta p+1
        lda #0
        ror
        sta p
        ldx #0
:       lda al,x
        sec
        sbc p
        sta al,x
        lda ah,x
        sbc p+1
        sta ah,x
        inx
        cpx #208
        bne :-
        rts
; both halves of a byte -> product with level lv
table:  lda lv
        asl
        asl
        asl
        asl
        clc
        adc #<nf
        sta p
        lda #>nf
        adc #0
        sta p+1
        ldy #15
:       lda (p),y
        pha
        .repeat 16, m
        sta TMP+256+m*16,y
        .endrepeat
        tya
        asl
        asl
        asl
        asl
        tax
        pla
        .repeat 16, m
        sta TMP+m,x
        .endrepeat
        dey
        bpl :-
        rts

