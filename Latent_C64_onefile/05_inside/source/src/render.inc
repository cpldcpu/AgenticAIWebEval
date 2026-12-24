; ---- the ray caster. One ray per character column, four versions for the four quadrants
; no multiplication for the distance (logarithms), products through squares: the position inside the square is the same
; for the whole picture, so it is written into the pointers once
.macro PROD16HI a1l, a2l, a1h, a2h      ; A = (Y * factor) >> 8
        sec
        lda (a1l),y
        sbc (a2l),y
        lda (a1h),y
        sbc (a2h),y
.endmacro
.macro CAST east, south
        .local fyl, fxs, fxc, fxt, AX1L, AX2L, AX1H, AX2H, AY1L, AY2L, AY1H, AY2H, noh, yl, yl2, xs, xc, xt, yt, xwall, ywall, begin, near, dist, n2, kno, kl1, kl0
        AX1L = qx1l+2*east
        AX2L = qx2l+2*east
        AX1H = qx1h+2*east
        AX2H = qx2h+2*east
        AY1L = qy1l+2*south
        AY2L = qy2l+2*south
        AY1H = qy1h+2*south
        AY2H = qy2h+2*south
        stx jx
        ldy TANL,x
        sty tl
        PROD16HI AX1L, AX2L, AX1H, AX2H
        clc
        adc gy+south
        sta frac
        ldy TANH,x
        sty th
        beq noh
        lda #0
        adc #0
        sta cnt
        sec
        lda (AX1L),y
        sbc (AX2L),y
        sta t
        lda (AX1H),y
        sbc (AX2H),y
        clc
        adc cnt
        sta cnt
        lda t
        adc frac
        sta frac
        lda cnt
        adc #0
        jmp begin
; a flat ray: at most one square north or south for each one east or west
noh:    ldx start0
        stx org
        ldy #REACH
        bcc fxs
fyl:    txa
    .if south
        axs #$f0
    .else
        axs #$10
    .endif
        lda MAP,x
        bmi fxs
        beq fxs
        jmp ywall
fxs:    dey
        bpl :+
        jmp toofar
:
    .if east
        inx
    .else
        dex
    .endif
        lda MAP,x
        bne fxt
fxc:    lda frac
        clc
        adc tl
        sta frac
        bcc fxs
        bcs fyl
fxt:    bmi :+
        jmp xwall
:       cmp #$c0
    .if east
        bcs fxc
    .else
        bcc fxc
    .endif
        sty cnt
        jsr jumps
        ldy cnt
        jmp fxc
begin:  tay
        ldx start0
        stx org
        cpy #0
        beq xs
yl:     txa                     ; one square north or south
    .if south
        axs #$f0
    .else
        axs #$10
    .endif
        lda MAP,x
        bne yt
yl2:    dey
        bne yl
xs:                             ; one square east or west
    .if east
        inx
    .else
        dex
    .endif
        lda MAP,x
        bne xt
xc:     lda frac
        clc
        adc tl
        sta frac
        lda th
        adc #0
        tay
        beq xs
        jmp yl
yt:     bmi yl2
        jmp ywall
xt:     bpl xwall
        cmp #$c0                ; a doorway: the ray goes on in another room
    .if east
        bcs xc
    .else
        bcc xc
    .endif
        jsr jumps
        jmp xc
xwall:  cmp #4
        bne :+
    .if east
        lda ROOMT-1,x
    .else
        lda ROOMT+1,x
    .endif
:       sta v
        txa
    .if east
        sec
        sbc org
    .else
        eor #$ff
        sec
        adc org
    .endif
        asl
        asl
        asl
        asl
        sta n1
        ldy jx
        cmp #$10
        beq :+
        ora dxh+east
        tax
        lda LOGB-16,x
        clc
        adc LCA,y
        bcc :++
        lda #255
        bne :++
:       lda lsx+east
        jsr nearby
:       sta l
        lda #0
        sta side
        lda frac
    .if east <> south
        eor #$ff
    .endif
        jmp tail
ywall:  cmp #4
        bne :+
    .if south
        lda ROOMT-16,x
    .else
        lda ROOMT+16,x
    .endif
:       sta v
        lda jx
        eor #$ff
        tay
        txa
    .if south
        sec
        sbc org
    .else
        eor #$ff
        sec
        adc org
    .endif
    .if east <> south
        clc
        adc #15
    .endif
        and #$f0
        sta n1
        cmp #$10
        beq :+
        ora dyh+south
        tax
        lda LOGB-16,x
        clc
        adc LCA,y
        bcc :++
        lda #255
        bne :++
:       lda lsy+south
        jsr nearby
:       sta l
        lda #1
        sta side
        ldx TANH,y
        lda TANL,y
        sta kl
        tay
        PROD16HI AY1L, AY2L, AY1H, AY2H
        clc
        adc gx+east
        cpx #0
        beq kno
        sta u
        txa
        tay
        sec
        lda (AY1L),y
        sbc (AY2L),y
        clc
        adc u
kno:    sta u
        lda n1
        lsr
        lsr
        lsr
        lsr
        tax
        lda u
        jmp kl0
kl1:    clc
        adc kl
kl0:    dex
        bne kl1
    .if east = south
        eor #$ff
    .endif
        jmp tail
.endmacro
toofar: lda #255                ; a flat ray gives up in the dark
        sta l
        lda #1
        sta v
        lda #0
        sta side
        sta n1
        jmp tail
jumps:  and #$7f
        tay
        lda JUMP,y
        sta t
        clc
        adc org
        sta org
        txa
        clc
        adc t
        tax
        rts
nearby: clc                     ; closer than one square: the finer logarithm
        adc LCA,y
        bcs :+
        sbc #191
        bcs :++
        lda #0
        rts
:       adc #63
        bcc :+
        lda #255
:       rts

.macro SETQ ptr, page, val      ; val: the low byte
        lda val
        sta ptr
        lda #>(page)
        sta ptr+1
.endmacro
render: lda py+1                ; what stays the same in this picture
        asl
        asl
        asl
        asl
        ora px+1
        sta start0
        lda px
        sta gx+1
        eor #$ff
        sta gx
        lda py
        sta gy+1
        eor #$ff
        sta gy
        ldx #1
:       lda gx,x                ; distance to the next line heading east = 255 - px = gx west, and the other way round
        tay
        lda LOGS,y
        pha
        tya
        lsr
        lsr
        lsr
        lsr
        pha
        lda gy,x
        tay
        lda LOGS,y
        sta t
        tya
        lsr
        lsr
        lsr
        lsr
        sta u
        txa
        eor #1
        tay
        lda t
        sta lsy,y
        lda u
        sta dyh,y
        pla
        sta dxh,y
        pla
        sta lsx,y
        dex
        bpl :-
        .repeat 2, i
        SETQ qx1l+2*i, Q1L, gx+1-i
        SETQ qx1h+2*i, Q1H, gx+1-i
        SETQ qx2l+2*i, Q2L, gx+i
        SETQ qx2h+2*i, Q2H, gx+i
        SETQ qy1l+2*i, Q1L, gy+1-i
        SETQ qy1h+2*i, Q1H, gy+1-i
        SETQ qy2l+2*i, Q2L, gy+i
        SETQ qy2h+2*i, Q2H, gy+i
        .endrepeat
        jsr columns
        jmp draw

; one ray: column in X
column: lda pa
        clc
        adc OFFL,x
        tay
        lda pa+1
        adc OFFH,x
        lsr
        bcs odd
        and #1
        sty jx
        ldx jx
        cmp #0
        beq q0
        jmp q2
odd:    and #1
        sta t
        tya
        eor #$ff
        tax
        lda t
        bne :+
        jmp q1
:       jmp q3
q0:     CAST 1, 1
q1:     CAST 0, 1
q2:     CAST 0, 0
q3:     CAST 1, 0
; what the ray found is kept: height logarithm, place on the wall, texture and side, distance in squares
tail:   ldx col
        sta UR,x
        lda l
        sec
        sbc LCO,x
        bcs :+
        lda #0
:       sta LR,x
        lda v
        asl
        asl
        asl
        ora side
        sta VR,x
        lda n1
        sta NR,x
        rts

; ---- all columns: first every fourth, then the ones between. Between two rays that met the same wall no third ray is needed
.macro BETWEEN d, first, last, step
        .local next, ray, more, other
        ldx #first
next:   lda VR+d,x
        cmp VR-d,x
        bne other
        lda NR+d,x
        cmp NR-d,x
        bne other
    .if d > 1                   ; further apart: only if the distance hardly changes
        lda LR-d,x
        sec
        sbc LR+d,x
        clc
        adc #12
        cmp #24
        bcs ray
    .endif
        lda VR+d,x
        sta VR,x
        lda NR+d,x
        sta NR,x
        lda LR-d,x
        clc
        adc LR+d,x
        ror
        sta LR,x
        lda UR+d,x              ; the place on the wall always grows to the right
        sec
        sbc UR-d,x
        lsr
        clc
        adc UR-d,x
        sta UR,x
more:   txa
        axs #step
        bcc :+
        cpx #last
        bcs next
        bcc :+
other:                          ; two walls, but deep in the fog: nobody sees the difference
        lda LR-d,x
    .if d = 1
        cmp #FAR
        bcc ray
        ldy LR+d,x
        cpy #FAR
    .else
        cmp #FAR2
        bcc ray
        ldy LR+d,x
        cpy #FAR2
    .endif
        bcc ray
        sta LR,x
        lda UR-d,x
        sta UR,x
        lda VR-d,x
        sta VR,x
        lda NR-d,x
        sta NR,x
        jmp more
ray:    stx col
        jsr column
        ldx col
        jmp more
:
.endmacro
columns:ldx #0
        stx col
        jsr column
        ldx #33
:       stx col
        jsr column
        lda col
        ldx #$ff
        axs #4
        bcs :-
        BETWEEN 2, 31, 3, 4
        BETWEEN 1, 32, 2, 2
        rts

.macro DRAW old, SL_, SH_, BL_, BH_
        .local op, wall, nobg, next
        ldx #33
next:   ldy LR,x
        lda HT,y
        sta h
        lda FT,y
        clc
        adc VR,x                ; texture * 8 + side + fog
        tay
        lda UR,x
        lsr
        lsr
        lsr
        lsr
        lsr
        clc
        adc TB,y
        sta tp+1
        ldy h
        lda UR,x
        asl
        asl
        asl
        and #$e0
        ora FORCE,y
        sta tp
        lda SL_,y
        sta wall+1
        lda SH_,y
        sta wall+2
        lda HALF,y
        cmp old,x
        bcs nobg
        sta t                   ; the wall was higher here: ceiling and floor
        ldy old,x
        sta old,x
        lda BL_,y
        sta op+1
        lda BH_,y
        sta op+2
        tya
        sec
        sbc t
        tay
op:     jsr $ffff
        jmp wall
nobg:   sta old,x
wall:   jsr $ffff
        dex
        bpl next
        rts
.endmacro
draw:   lda buf
        beq draw0
        jmp draw1
draw0:  DRAW old0, S0L, S0H, B0L, B0H
draw1:  DRAW old1, S1L, S1H, B1L, B1H
