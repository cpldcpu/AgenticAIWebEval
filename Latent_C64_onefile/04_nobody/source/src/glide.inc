; From face to face: every patch goes to its new level step by step, by its own timetable
        .segment "MORE"
; ---- the glide. First the goals and the time of the first step of every patch
goals:  ldx #207
g1:     lda cur,x
        sta begin,x
        jsr goal1
        dex
        cpx #$ff
        bne g1
        rts
goal1:     lda al,x
        sta lx
        lda ah,x
        sta ly
        lda G2lo,x
        sta p
        lda G2hi,x
        sta p+1
        jsr level
        cmp #LMAX+1
        bcc :+
        lda #LMAX
:       sta goal_,x
        jmp due

; X = patch: when is its next step? The table is made for the way up; the way down is its mirror image
due:    ldy goal_,x
        lda cur,x
        cmp goal_,x
        beq dnever
        bcs ddown
        lda begin,x             ; up
        sta from
        lda cur,x               ; k-a-1 with k = cur+1
        sec
        sbc from
        jsr dlook
        sta ntime,x
        rts
ddown:  lda begin,x             ; from b = begin down to a = goal: level k = cur is left
        tay
        lda goal_,x
        sta from
        lda cur,x
        sec
        sbc from
        sec
        sbc #1
        jsr dlook
        eor #$ff
        sta ntime,x
        rts
dnever: lda #$ff
        sta ntime,x
        rts
; entry A of the way from "from" up to Y
dlook:  sta t
        lda TAUOlo,y
        clc
        adc t
        sta p
        lda TAUOhi,y
        adc #0
        sta p+1
        sty t
        ldy from
        beq :++
:       lda p                   ; ways that begin lower come first: y, y-1, y-2 ... entries
        clc
        adc t
        sta p
        bcc *+4
        inc p+1
        dec t
        dey
        bne :-
:       lda (p),y
        rts

glide:  lda #0
        sta passes
        sta passes+1
        sta now
gtime:  ldx #206
gscan:  lda now
        cmp ntime,x
        bcs gfire
gback:  dex
        cpx #$ff
        bne gscan
        ldx #1                  ; a row of the picture for every tick
        jsr draw
        lda now
        lsr                     ; the melody changes note by note as well
        lsr
        lsr
        lsr
        lsr
        tax
        lda mnew,x
        sta mel,x
        lda now
        cmp #$fe
        beq gend
        clc
        adc tstep
        bcs :+
        cmp #$fe
        bcc :++
:       lda #$fe
:       sta now
        cmp #60
        bcc gtime
        lda qpend               ; the question comes while the face is melting
        beq gtime
        jsr ask
        jmp gtime
gend:   ldx #48
        jsr draw
        rts
gfire:  stx xs
        jsr step
        ldx rpass
        jsr draw
        ldx xs
        jsr due
        inc passes
        bne gscan
        inc passes+1
        bne gscan

draw:   lda hide
        bne dhide
        stx ndraw               ; X rows, in scattered order
:       lda drow
        clc
        adc #29
        cmp #48
        bcc :+
        sbc #48
:       sta drow
        tax
        jsr drawrow
        dec ndraw
        bne :--
dhide:  rts

; patch X goes one level towards its goal
step:   txa
        cmp #104
        bcs :+
        asl
        bcc :++
:       sbc #104
        asl
        ora #1
:       sta unit
        cmp #175
        bcs coarse
        ldy #0                  ; which place?
        sec
:       sbc #7
        iny
        bcs :-
        dey
        cpy pos
        beq there
        sty pos
        tya
        ldy #0
        sec
:       sbc #5
        iny
        bcs :-
        dey
        sty gy
        adc #5
        sta gx
        jsr place
there:  jsr source
        ldx xs
        lda goal_,x
        cmp cur,x
        jsr onestep
        jmp run

coarse: sbc #175
        tay
        lda #<QW
        sta qr+1
        lda #>QW
        sta qr+2
        cpy #0
        beq :++
:       lda qr+1
        clc
        adc #72
        sta qr+1
        bcc *+5
        inc qr+2
        dey
        bne :-
:       lda goal_,x
        cmp cur,x
        jsr onestep
        ldy #71
qr:     ldx $ffff,y
        lda QE,y
qc1:    clc
qd1:    adc $ff00,x
        sta QE,y
        lda QO,y
qc2:    clc
qd2:    adc $ff00,x
        sta QO,y
        dey
        bpl qr
        lda #$ff                ; the picture has to fetch them again
        sta qrow
        rts
        .code
; one level up or down: chooses the table of differences and add or subtract. X = unit, carry from the comparison goal - current
onestep:bcc odown
        inc cur,x
        lda cur,x
        ldx #$18                ; clc
        ldy #$7d                ; adc abs,x
        bne oset
odown:  lda cur,x
        dec cur,x
        ldx #$38                ; sec
        ldy #$fd                ; sbc abs,x
oset:   sec
        sbc #1
        asl
        adc #>D
        sta t
        cpx odir
        bne :+
        jmp osame
:
        stx odir
        stx qc1
        stx qc2
        sty qd1
        sty qd2
        .repeat 16, R
        stx blk+28*R+8
        stx blk+28*R+18
        sty blk+28*R+9
        sty blk+28*R+19
        .endrepeat
osame:  lda t
        sta qd1+2
        jsr dhigh
        rts
odir:   .byte 0

        .segment "MID"
source: ldx unit
        lda PAlo,x
        sta lx
        lda PAhi,x
        sta ly
        .repeat 16, R
        lda lx
        clc
        adc #8*R
        sta blk+28*R+3
        lda ly
        adc #0
        sta blk+28*R+4
        .endrepeat
        rts
dhigh:  .repeat 16, R
        sta blk+28*R+11
        .endrepeat
        clc
        adc #1
        sta qd2+2
        .repeat 16, R
        sta blk+28*R+21
        .endrepeat
        rts

        .segment "HI"
run:                            ; 16 rows of 16 values
blk:    .repeat 16, R
        .scope
        ldy #7
l:      ldx $ffff,y
        lda $ffff,y
        clc
        adc $ff00,x
        sta $ffff,y
        lda $ffff,y
        clc
        adc $ff00,x
        sta $ffff,y
        dey
        bpl l
        .endscope
        .endrepeat
        rts
place:  lda gy                  ; where the 16 rows of this place are
        asl
        asl
        asl
        tax
        lda gx
        asl
        asl
        sta lx
        .repeat 16, R
        lda rlo+R,x
        clc
        adc lx
        sta blk+28*R+6
        sta blk+28*R+13
        sta blk+28*R+16
        sta blk+28*R+23
        lda rhi+R,x
        adc #0
        sta blk+28*R+7
        sta blk+28*R+14
        sbc #>(EP-OP)-1         ; carry is clear: subtracts one more
        sta blk+28*R+17
        sta blk+28*R+24
        .endrepeat
        rts
        .code
        .include "gen_t.inc"

; ---- the picture, one row (X): sums -> 16 shades -> two neighbours are one byte of dots, four lines each
drawrow:txa
        lsr
        lsr
        cmp qrow
        beq pold
        sta qrow                ; the 12 coarse values behind this row, each for two columns
        asl
        sta t
        asl
        clc
        adc t
        tay
        stx px
        ldx #0
:       lda QE,y
        sta qa,x
        sta qa+1,x
        lda QO,y
        sta qa+2,x
        sta qa+3,x
        iny
        inx
        inx
        inx
        inx
        cpx #24
        bne :-
        ldx px
pold:   lda rlo,x
        sta pe+1
        sta po+1
        lda rhi,x
        sta pe+2
        sec
        sbc #>(EP-OP)
        sta po+2
        lda bmlo,x
        sta d0+1
        clc
        adc #1
        sta d1+1
        adc #1
        sta d2+1
        adc #1
        sta d3+1
        lda bmhi,x
        sta d0+2
        sta d1+2
        sta d2+2
        sta d3+2
        ldx #23
        ldy #184
pe:     lda $ffff,x
        clc
        adc qa,x
        sta s1+1
s1:     lda SH
        sta t
po:     lda $ffff,x
        clc
        adc qa,x
        sta s2+1
s2:     lda SL
        ora t
        stx px
        tax
        lda PT,x
d0:     sta $ffff,y
        lda PT+$100,x
d1:     sta $ffff,y
        lda PT+$200,x
d2:     sta $ffff,y
        lda PT+$300,x
d3:     sta $ffff,y
        ldx px
        tya
        sec
        sbc #8
        tay
        dex
        bpl pe
        rts
