; The live cube. Rotation, projection, stripes and colour cells are calculated for every picture.
; Two buffers of 16 columns x 128 lines take one dot per column and stripe edge (CB: edges of the cyan stripes, SB: the outline). A picture is what
; you get when these dots are added up from top to bottom with XOR. Address in a buffer: column * 128 + line.
; Inside the outline a cell has red paper and cyan ink. On the outline black is needed as well, so there a cell is all red or all cyan.
CB      EQU $A000
SB      EQU $A800
CTOP    EQU 4                   ; first cell row and column of the 128 x 128 dots on the screen
CLEFT   EQU 8
                                ; offsets in the page ranges; 0: highest line of the upper side
UPHI    EQU 16
LOLO    EQU 32
LOHI    EQU 48
OLD     EQU 64                  ; 64: first, 80: end row of each column on screen 5; 96, 112 on screen 7

; HL = B * C, both without sign; changes A, DE
umul:   ld a,b
        add a,c
        ld l,a
        ld a,SQL
        adc a,0
        ld h,a
        ld a,b
        sub c
        jr nc,.p
        neg
.p:     ld e,a
        ld d,SQL
        ld a,(de)
        ex de,hl                ; DE: square of the sum, HL: of the difference
        ld a,(de)
        sub (hl)
        ld c,a
        inc d
        inc d
        inc h
        inc h
        ld a,(de)
        sbc a,(hl)
        ld h,a
        ld l,c
        ret

; HL = B * C with signs, -127 to 127
smul:   ld a,b
        xor c
        push af
        ld a,b
        or a
        jp p,.b
        neg
        ld b,a
.b:     ld a,c
        or a
        jp p,.c
        neg
        ld c,a
.c:     call umul
        pop af
        ret p
neghl:  xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ret

; ---- the picture

; angles in (ang_a), (ang_b)
cube:   ld h,SIN
        ld a,(ang_a)
        ld l,a
        ld b,(hl)               ; sin a
        add a,64
        ld l,a
        ld c,(hl)               ; cos a
        ld (ca),bc
        ld a,(ang_b)
        ld l,a
        ld d,(hl)
        add a,64
        ld l,a
        ld e,(hl)
        ld (cb),de
        ; U = 127 cos a, sin a sin b, -sin a cos b    V = 0, 127 cos b, 127 sin b    W = 127 sin a, -cos a sin b, cos a cos b
        ld a,(ca)
        call t127
        ld (vu),hl
        ld a,(sa)
        call t127
        ld (vw),hl
        ld hl,0
        ld (vv),hl
        ld a,(cb)
        call t127
        ld (vv+2),hl
        ld a,(sb)
        call t127
        ld (vv+4),hl
        ld a,(sa)
        ld b,a
        ld a,(sb)
        ld c,a
        call smul
        ld (vu+2),hl
        ld a,(sa)
        ld b,a
        ld a,(cb)
        ld c,a
        call smul
        call neghl
        ld (vu+4),hl
        ld a,(ca)
        ld b,a
        ld a,(sb)
        ld c,a
        call smul
        call neghl
        ld (vw+2),hl
        ld a,(ca)
        ld b,a
        ld a,(cb)
        ld c,a
        call smul
        ld (vw+4),hl

        xor a                   ; turn the three axes towards the viewer
        ld (odd),a
        ld hl,vu
        call front
        ld (see_u),a
        ld hl,vw
        call front
        ld (see_w),a
        ld hl,vv
        call front
        ld (see_v),a

        ld hl,vv                ; the points at which stripes begin and end, along V and along U
        ld de,listv
        call fifths
        ld hl,vu
        ld de,listu
        call fifths

        ld hl,ranges            ; no column has been touched
        ld b,2
.r:     ld a,$FF
        DUP 16
        ld (hl),a
        inc l
        EDUP
        xor a
        DUP 16
        ld (hl),a
        inc l
        EDUP
        djnz .r

        ; the points. F: edge U + W, A: edge U - W, B: edge W - U; T0: on the top at W, T1: at -W
        ld hl,vu
        ld de,vw
        ld c,0
        call base
        ld hl,listv
        ld iy,PF
        ld b,6
        call points
        ld a,(see_u)
        or a
        jr nz,.a6
        ld a,(see_v)
        or a
        jr z,.noa
        ld b,1
        jr .a1
.a6:    ld b,6
.a1:    push bc
        ld hl,vu
        ld de,vw
        ld c,1                  ; U - W
        call base
        pop bc
        ld hl,listv
        ld iy,PA
        call points
.noa:   ld a,(see_w)
        or a
        jr nz,.b6
        ld a,(see_v)
        or a
        jr z,.nob
        ld b,1
        jr .b1
.b6:    ld b,6
.b1:    push bc
        ld hl,vw
        ld de,vu
        ld c,1                  ; W - U
        call base
        pop bc
        ld hl,listv
        ld iy,PB
        call points
.nob:   ld a,(see_v)
        or a
        jr z,.notop
        ld hl,vv
        ld de,vw
        ld c,0
        call base
        ld hl,listu + 6
        ld iy,PT0 + 2
        ld b,4
        call points
        ld hl,vv
        ld de,vw
        ld c,1
        call base
        ld hl,listu + 6
        ld iy,PT1 + 2
        ld b,5
        call points
.notop:
        ld a,(see_u)            ; rounding must not put a stripe's corner beside the outline
        or a
        ld hl,PA
        call nz,clamp
        ld a,(see_w)
        or a
        ld hl,PB
        call nz,clamp
        ld a,(see_u)
        ld hl,see_w
        cp (hl)
        ld hl,PF
        call nz,clamp
        ld a,(see_v)
        or a
        ld de,(PA)
        ld a,(PT1 + 10)
        ld hl,PT1 + 2
        call nz,clamp2
        ; the edges of the cyan stripes
        ld a,(see_u)
        or a
        ld hl,edges_u
        call nz,edges
        ld a,(see_w)
        or a
        ld hl,edges_w
        call nz,edges
        ld a,(see_u)
        ld hl,see_w
        cp (hl)
        ld hl,edges_one
        call nz,edges
        ld a,(see_v)
        or a
        ld hl,edges_top
        call nz,edges
        ; the outline
        ld a,(see_u)
        add a,a
        ld b,a
        ld a,(see_w)
        or b
        add a,a
        ld b,a
        ld a,(see_v)
        or b                    ; 4 U + 2 W + V
        add a,a
        ld l,a
        ld h,0
        ld de,loops
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call outline
        jp fill

t127:   ld l,0                  ; HL = 127 * A
        or a                    ; = 128 A - A
        ld h,a
        sra h
        rr l
        ld e,a
        rla
        sbc a,a
        ld d,a
        or a
        sbc hl,de
        ret

; HL: an axis. If it points away from the viewer it is turned round. A = 1 if its face is seen
front:  push hl
        inc hl
        inc hl
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        bit 7,d
        jr nz,.near
        ld a,d
        or e
        jr z,.no                ; exactly from the side
        ld a,(odd)
        xor 1
        ld (odd),a
        push hl
        ld b,3
.n:     xor a
        sub (hl)
        ld (hl),a
        inc hl
        ld a,0
        sbc a,(hl)
        ld (hl),a
        inc hl
        djnz .n
        pop hl
        xor a
        sub e
        ld e,a
        sbc a,a
        sub d
        ld d,a
.near:  ld hl,3175              ; seen if the axis is less than -3175 there: the camera is not infinitely far away
        add hl,de
        bit 7,h
        ld a,1
        ret nz
.no:    xor a
        ret

; HL: axis x, DE: list of x, 3/5 x, 1/5 x, -1/5 x, -3/5 x, -x
fifths: push de
        pop ix
        ld b,3
.c:     push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld (ix+0),e
        ld (ix+1),d
        ld h,d
        ld l,e
        call neghl
        ld (ix+30),l
        ld (ix+31),h
        ld h,d                  ; a fifth: 1/8 + 1/16 + 1/128 + 1/256
        ld l,e
        DUP 3
        sra h
        rr l
        EDUP
        ld d,h
        ld e,l
        sra h
        rr l
        ex de,hl
        add hl,de               ; HL = 1/8 + 1/16
        DUP 3
        sra d
        rr e
        EDUP
        add hl,de
        sra d
        rr e
        add hl,de
        ld (ix+12),l
        ld (ix+13),h
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        ld (ix+6),l
        ld (ix+7),h
        call neghl
        ld (ix+24),l
        ld (ix+25),h
        ex de,hl
        call neghl
        ld (ix+18),l
        ld (ix+19),h
        inc ix
        inc ix
        pop hl
        pop bc
        djnz .c
        ret

; the point from which a row of points starts: (HL) + (DE), with C = 1: (HL) - (DE). 128 is added for rounding
base:   ld a,c
        or a
        ld bc,128
        jr nz,.minus
        MACRO SUM3 op1_,op2_,lo_,hi_
        ld a,(hl)
        add a,c
        ld ixl,a
        inc hl
        ld a,(hl)
        adc a,b
        ld ixh,a
        inc hl
        ex de,hl
        ld a,ixl
        op1_ (hl)
        ld (lo_),a
        inc hl
        ld a,ixh
        op2_ (hl)
        ld (hi_),a
        inc hl
        ex de,hl
        ENDM
        SUM3 add,adc,points.xl+1,points.xh+1
        SUM3 add,adc,points.yl+1,points.yh+1
        SUM3 add,adc,points.zl+1,points.zh+1
        ret
.minus: SUM3 sub,sbc,points.xl+1,points.xh+1
        SUM3 sub,sbc,points.yl+1,points.yh+1
        SUM3 sub,sbc,points.zl+1,points.zh+1
        ret

; B points: base + vector (HL), projected, to (IY)
points: push bc
        ld a,(hl)
        inc hl
.xl:    add a,0
        ld a,(hl)
        inc hl
.xh:    adc a,0
        ld b,a                  ; x
        ld a,(hl)
        inc hl
.yl:    add a,0
        ld a,(hl)
        inc hl
.yh:    adc a,0
        ld (.y+1),a
        ld a,(hl)
        inc hl
.zl:    add a,0
        ld a,(hl)
        inc hl
.zh:    adc a,0
        ld (.r+1),a
        push hl
.r:     ld a,(REC * 256)
        ld c,a
        ld (.c+1),a
        ld a,b
        call .scale
        ld (iy+0),a
        inc iy
.y:     ld a,0
.c:     ld c,0
        call .scale
        ld (iy+0),a
        inc iy
        pop hl
        pop bc
        djnz points
        ret
.scale: or a                    ; A * C / 256, rounded, + 64
        jp p,.pos
        neg
        call .mul
        neg
        add a,64
        ret
.pos:   call .mul
        add a,64
        ret
.mul:   ld b,a
        add a,c
        ld l,a
        ld h,SQL
        jr nc,.m1
        inc h
.m1:    ld a,b
        sub c
        jr nc,.m2
        neg
.m2:    ld e,a
        ld d,SQL
        ld a,(hl)
        ex de,hl
        sub (hl)
        ld c,a
        inc d
        inc d
        inc h
        inc h
        ld a,(de)
        sbc a,(hl)
        sla c
        adc a,0
        ret

; six points (HL): the inner four between the outer two, from left to right
clamp:  ld e,(hl)
        ld a,l
        add a,10
        ld l,a
        ld c,(hl)
        ld a,l
        sub 8
        ld l,a
        ld a,c
clamp2: cp e
        jr nc,.o                ; E: the smaller x, D: the larger one
        ld d,e
        ld e,a
        jr .g
.o:     ld d,a
.g:     ld b,4
.p:     ld a,(hl)
        cp e
        jr nc,.p1
        ld a,e
.p1:    cp d
        jr c,.p2
        ld a,d
.p2:    ld (hl),a
        inc l
        inc l
        djnz .p
        ret

; pairs of points (HL), 255 ends
edges:  ld a,(hl)
        inc a
        ret z
        dec a
        ld e,a
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld d,high pts
        ex de,hl
        ld b,(hl)
        inc l
        ld c,(hl)
        ld l,a
        ld d,(hl)
        inc l
        ld e,(hl)
        call plain.seg
        pop hl
        jr edges

        MODULE plain
        DEFINE NOTED 0
        INCLUDE "seg.asm"
        ENDMODULE
        MODULE noted
        UNDEFINE NOTED
        DEFINE NOTED 1
        INCLUDE "seg.asm"
        ENDMODULE
fragment: exx                   ; eight dots, A lines lower at the end
        ld l,a
        ld h,FRAG
        ld e,(hl)
        inc h
        ld d,(hl)
        ex de,hl
        jp (hl)
steep:  exx                     ; too steep for the prepared pieces: dot by dot
        push bc
        ld a,e
.m8:    sub 0
        ld e,a
        ld bc,8 * 256 + 128
.p:     ld a,(hl)
        xor c
        ld (hl),a
        rrc c
        ld a,e
.ml:    add a,0
        ld e,a
        ld a,l
.mh:    adc a,0
        ld l,a
        djnz .p
        pop bc
        ret
        FRAGMENTS

; the outline: points (HL) in a circle, 255 ends. For every column the highest and lowest line of the upper and of the lower side is noted
outline: ld a,$FF
        ld (left),a
        xor a
        ld (right),a
        ld a,(hl)
        ld (.first+1),a
.next:  ld e,(hl)
        inc hl
        ld a,(hl)
        cp $FF
        jr nz,.go
.first: ld a,0
        jr .one
.go:    call .one
        jr .next
.one:   push hl
        ld d,high pts
        ex de,hl
        ld b,(hl)
        inc l
        ld c,(hl)
        ld l,a
        ld d,(hl)
        inc l
        ld e,(hl)
        ld a,(left)
        cp b
        jr c,.l
        ld a,b
        ld (left),a
.l:     ld a,(right)
        cp b
        jr nc,.r
        ld a,b
        ld (right),a
.r:     ld a,b                  ; from left to right: the upper side, if the axes have not been mirrored
        cp d
        jr z,.none
        sbc a,a
        ld l,a
        ld a,(odd)
        neg                     ; 0 -> 0, 1 -> FF
        xor l
        and LOLO
        ld (side),a
        call noted.seg
.none:  pop hl
        ret

; IY: the column's place in the table; the piece of the line went from line (note.old) to line L
note:   ld a,l
        and 127
        ld c,a
.old:   ld a,0
        and 127
        cp c
        jr c,.up
        ld d,a
        ld a,c
        ld c,d
.up:    cp (iy+0)               ; A: the higher end, C: the lower one
        jr nc,.n1
        ld (iy+0),a
.n1:    ld a,c
        cp (iy+16)
        jr c,.n2
        ld (iy+16),a
.n2:    inc iyl
        ret

        MACRO NEXTROW                   ; in the other registers; the attribute's low byte is that of the bitmap
        ld a,c
        add a,32
        ld c,a
        jr nc,.same
        inc b
        exx
        ld e,a
        jr .go
.same:  exx
        ld e,a
        ld a,d
        sub 8
        ld d,a
.go:    dec ixl
        ENDM
        MACRO EDGELINE
        xor (hl)
        ld (de),a
        ld (hl),0
        inc l
        inc d
        ENDM
        MACRO EDGECELLS                 ; IXL cells with a piece of the outline
.e:     ld a,iyh                ; the stripes are only needed for the choice of the colour, lines 3 and 4
        pop bc
        xor c
        xor b
        pop bc
        xor c
        xor b
        ld ixh,a
        pop bc
        xor c
        exx
        ld e,a
        exx
        xor b
        pop bc
        xor c
        xor b
        ld iyh,a
        ld a,iyl
        EDGELINE
        EDGELINE
        EDGELINE
        EDGELINE
        ld c,a
        EDGELINE
        ld b,a
        EDGELINE
        EDGELINE
        EDGELINE
        ld iyl,a
        ld a,c
        exx
        ld l,a
        ld h,POP1
        ld d,(hl)
        exx
        ld a,b
        exx
        ld l,a
        ld a,(hl)
        add a,d
        ld d,a                  ; dots of the object
        ld h,POP2
        ld a,ixh
        ld l,a
        ld a,(hl)
        ld l,e
        add a,(hl)              ; twice the dots of the cyan stripes
        ld l,a
        ld a,d
        cp l
        ld a,2
        jr nc,.red
        ld a,5
.red:   ld (bc),a
        NEXTROW
        jp nz,.e
        ENDM

; ---- from the buffers to the hidden screen, column by column
fill:   ld (.sp+1),sp
        ld a,(right)            ; columns from left / 8 to (right - 1) / 8
        dec a
        rrca
        rrca
        rrca
        and 31
        ld (.cr+1),a
        ld a,(left)
        rrca
        rrca
        rrca
        and 31
        ld (.cl+1),a
        xor a
.col:   ld (column),a
        ld c,a
        ld h,high ranges
        ld a,(hidden)           ; the rows that this screen showed last time
        rlca
        and 1
        rrca
        rrca
        rrca
        add a,OLD
        add a,c
        ld l,a
        ld (.old+1),hl
        ld d,(hl)
        add a,16
        ld l,a
        ld e,(hl)               ; D to E
        ld a,c
.cl:    cp 0
        jp c,.empty
.cr:    cp 0
        jr z,.in
        jp nc,.empty
.in:    ld l,c                  ; first row: (highest line - 2) / 8
        ld a,(hl)
        sub 2
        rrca
        rrca
        rrca
        and 31
        ld (.r0+1),a
        ld a,c
        add a,LOHI
        ld l,a
        ld a,(hl)               ; row behind the last one
        add a,7
        rrca
        rrca
        rrca
        and 31
        ld b,a
        ld (.r1+1),a
        ld a,c                  ; the first and the last column may be cut: no inner cells there
        ld hl,.cl+1
        cp (hl)
        jr nz,.nl
        ld a,(left)
        and 7
        jr nz,.strip
.nl:    ld a,c
        ld hl,.cr+1
        cp (hl)
        jr nz,.nr
        ld a,(right)
        and 7
        jr nz,.strip
.nr:    ld h,high ranges
        ld a,c
        add a,UPHI
        ld l,a
        ld a,(hl)
        add a,7
        rrca
        rrca
        rrca
        and 31
        ld ixh,a                ; first inner row
        ld a,c
        add a,LOLO
        ld l,a
        ld a,(hl)
        rrca
        rrca
        rrca
        and 31
        ld ixl,a                ; behind the last inner row
        cp ixh
        jr z,.cut
        jr nc,.rows
        jr .cut
.strip: ld a,(.r0+1)            ; a narrow strip: a stripe may end a few lines beside the outline
        dec a
        jp m,.s1
        ld (.r0+1),a
.s1:    ld a,b
        cp 16
        jr z,.cut
        inc b
        inc a
        ld (.r1+1),a
.cut:   ld ixh,b
        ld ixl,b
.rows:  ld a,d                  ; clear what is left of the last picture: rows D to E without R0 to R1
.w1:    cp e
        jr nc,.wdone
.r0:    cp 0
        jr nc,.w2
        call wipe
        inc a
        jr .w1
.w2:
.r1:    ld a,0
        cp d
        jr nc,.w3
        ld a,d
.w3:    cp e
        jr nc,.wdone
        call wipe
        inc a
        jr .w3
.wdone:
        ld a,(.r0+1)
        ld b,a                  ; B: first row
        ld hl,(.old+1)          ; remember the rows
        ld (hl),b
        ld a,l
        add a,16
        ld l,a
        ld a,(.r1+1)
        ld (hl),a
        sub ixl
        ld (.n3+1),a
        ld a,(.r1+1)
        sub b
        ld (.rows_+1),a
        ld a,ixl
        sub ixh
        ld (.n2+1),a
        ld a,ixh
        sub b
        ld (.n1+1),a
        ld a,b                  ; addresses in the buffers
        add a,a
        add a,a
        add a,a
        ld l,a
        ld a,c
        srl a
        ld h,a
        jr nc,.even
        set 7,l
.even:  ld a,h
        add a,CB >> 8
        ld h,a
        ld (.cb+1),hl
        add a,(SB - CB) >> 8
        ld h,a
        push hl
        call cell               ; DE: screen, HL: attribute of row B, column C
        push hl
        exx
        pop bc
        exx
        pop hl
.cb:    ld sp,0
        xor a
        ld iyh,a                ; the two sums
        ld iyl,a
.n1:    ld a,0
        or a
        jp z,.inner
        ld ixl,a
        EDGECELLS
.inner:
.n2:    ld a,0
        or a
        jr z,.lower
        ld ixl,a
        ld iyl,$FF
        exx
        ld h,b
        ld l,c
        ld de,32
        exx
        ld (hl),0               ; the last dot of the upper side may lie on the first line here
        ld a,iyh
.i:     DUP 3
        pop bc
        xor c
        ld (de),a
        inc d
        xor b
        ld (de),a
        inc d
        EDUP
        pop bc
        xor c
        ld (de),a
        inc d
        xor b
        ld (de),a
        exx
        ld (hl),2 * 8 + 5
        add hl,de               ; + 32
        exx
        ld b,a
        ld a,e
        add a,32
        ld e,a
        jr c,.third
        ld a,d
        sub 7
        ld d,a
        ld a,b
        dec ixl
        jp nz,.i
        jr .idone
.third: inc d
        ld a,b
        dec ixl
        jp nz,.i
.idone: ld iyh,a
        exx
        ld b,h
        ld c,l
        exx
        ld a,l                  ; the outline has nothing here, but its address has to go on
        ld bc,(.n2+1)
        sla c
        sla c
        sla c
        add a,c
        ld l,a
.lower:
.n3:    ld a,0
        or a
        jp z,.done
        ld ixl,a
        EDGECELLS
.done:  ld (hl),0               ; and that of the lower side behind the last row
        ; the stack pointer stands behind the last dots of the stripes: empty the column
        pop hl                  ; and the line behind them
        ld hl,0
        push hl
.rows_: ld b,0
.clr:   push hl
        push hl
        push hl
        push hl
        djnz .clr
.sp:    ld sp,0
.nextc: ld a,(column)
        inc a
        cp 16
        jp nz,.col
        ret
.empty: ld a,d
.e1:    cp e
        jr nc,.old
        call wipe
        inc a
        jr .e1
.old:   ld hl,0
        ld (hl),16
        ld a,l
        add a,16
        ld l,a
        ld (hl),0
        jr .nextc

; the cell of row B, column C (C + CLEFT on the screen): DE bitmap, HL attribute; keeps B, C
cell:   ld a,b
        add a,CTOP
        ld e,a
        rrca
        rrca
        rrca
        and 3
        ld hl,hidden
        or (hl)
        ld d,a
        add a,$18
        ld h,a
        ld a,e
        rrca
        rrca
        rrca
        and $E0
        add a,c
        add a,CLEFT
        ld e,a
        ld l,a
        ld a,d                  ; bitmap: third * 8
        and 3
        add a,a
        add a,a
        add a,a
        push hl
        ld hl,hidden
        or (hl)
        pop hl
        ld d,a
        ret
; black cell: row A, column C; keeps A, C, DE
wipe:   push af
        push de
        ld b,a
        call cell
        ld (hl),0
        pop de
        pop af
        ret

        ALIGN 256
ranges: DS 64
        DUP 2
        DB 16,16,16,16,16,16,16,16,16,16,16,16,16,16,16,16
        DS 16
        EDUP
pts:    EQU ranges
PF      EQU ranges + 128
PA      EQU PF + 12
PB      EQU PA + 12
PT0     EQU PB + 12 - 2         ; its first and last point are F0 and B0, they are not needed twice
PT1     EQU PT0 + 12
        DS 64
        MACRO PAIR p_,i_,q_,j_
        DB low (p_ + 2 * i_),low (q_ + 2 * j_)
        ENDM
edges_u: PAIR PF,1,PA,1
        PAIR PF,2,PA,2
        PAIR PF,3,PA,3
        PAIR PF,4,PA,4
        PAIR PA,1,PA,2
        PAIR PA,3,PA,4
        DB 255
edges_w: PAIR PF,1,PB,1
        PAIR PF,2,PB,2
        PAIR PF,3,PB,3
        PAIR PF,4,PB,4
        PAIR PB,1,PB,2
        PAIR PB,3,PB,4
        DB 255
edges_one: PAIR PF,1,PF,2
        PAIR PF,3,PF,4
        DB 255
edges_top: PAIR PT0,1,PT1,1
        PAIR PT0,2,PT1,2
        PAIR PT0,3,PT1,3
        PAIR PT0,4,PT1,4
        PAIR PT0,1,PT0,2
        PAIR PT0,3,PT0,4
        PAIR PT1,1,PT1,2
        PAIR PT1,3,PT1,4
        DB 255
F0 EQU low PF
F5 EQU low (PF + 10)
A0 EQU low PA
A5 EQU low (PA + 10)
B0 EQU low PB
B5 EQU low (PB + 10)
G  EQU low (PT1 + 10)
loops:  DW 0,0,loop2,loop3,loop4,loop5,loop6,loop7
loop7:  DB F5,A5,A0,G,B0,B5,255 ; U, W and the top
loop6:  DB F5,A5,A0,F0,B0,B5,255
loop5:  DB F5,A5,A0,G,B0,F0,255
loop4:  DB F5,A5,A0,F0,255
loop3:  DB F5,F0,A0,G,B0,B5,255
loop2:  DB F5,F0,B0,B5,255
ang_a:  DB 0
ang_b:  DB 0
ca:     DB 0
sa:     DB 0
cb:     DB 0
sb:     DB 0
see_u:  DB 0
see_w:  DB 0
see_v:  DB 0
odd:    DB 0
left:   DB 0
right:  DB 0
side:   DB 0
column: DB 0
hidden: DB $C0                  ; $40: screen 5, $C0: screen 7
vu:     DS 6
vv:     DS 6
vw:     DS 6
listv:  DS 36
listu:  DS 36
