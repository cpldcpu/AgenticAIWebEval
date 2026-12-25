; The scenes that are calculated live, one routine per scene: it draws picture (pic) of (pics) on the hidden screen. Bank 4
        ORG $C000
        INCLUDE "live.inc"

; ---- common parts
; (vu), (vv), (vw): the axes after a turn by (ang_a) around the vertical one and a tilt by (ang_b). 8.8, length 63
; U = 127 cos a, sin a sin b, -sin a cos b    V = 0, 127 cos b, 127 sin b    W = 127 sin a, -cos a sin b, cos a cos b
axes:   ld h,SIN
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
        ret
t127:   ld l,0                  ; HL = 127 * A = 128 A - A
        or a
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

reset:  ld hl,ranges            ; no column has been touched
        ld b,2
.r:     ld a,$FF
        DUP 32
        ld (hl),a
        inc l
        EDUP
        xor a
        DUP 32
        ld (hl),a
        inc l
        EDUP
        dec b
        jp nz,.r
        ld a,$FF
        ld (left),a
        inc a
        ld (right),a
        ret

; the point from which a row of points starts: vector (HL). 128 is added for rounding
setbase: ld bc,128
        ld a,(hl)
        inc hl
        add a,c
        ld (points.xl+1),a
        ld a,(hl)
        inc hl
        adc a,b
        ld (points.xh+1),a
        ld a,(hl)
        inc hl
        add a,c
        ld (points.yl+1),a
        ld a,(hl)
        inc hl
        adc a,b
        ld (points.yh+1),a
        ld a,(hl)
        inc hl
        add a,c
        ld (points.zl+1),a
        ld a,(hl)
        adc a,b
        ld (points.zh+1),a
        ret
; (HL) = (HL) + (DE), vectors; keeps neither
addvec: ld b,3
.a:     ld a,(de)
        add a,(hl)
        ld (hl),a
        inc hl
        inc de
        ld a,(de)
        adc a,(hl)
        ld (hl),a
        inc hl
        inc de
        djnz .a
        ret
; (DE) = -(HL)
negvec: ld b,3
.n:     xor a
        sub (hl)
        ld (de),a
        inc hl
        inc de
        ld a,0
        sbc a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz .n
        ret

; B points: base + vector (HL), projected, to (IY): x + 128, y + 64
points: push bc
        ld a,(hl)
        inc hl
.xl:    add a,0
        ld a,(hl)
        inc hl
.xh:    adc a,0
        ld b,a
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
.r:     ld a,(RECCUBE * 256)    ; the page is changed by each scene
        ld c,a
        ld a,(size)
        inc a
        jr z,.whole
        push bc                 ; smaller: * size / 256
        dec a
        ld b,a
        call umul
        ld a,h
        pop bc
        ld c,a
.whole: ld a,c
        ld (.c+1),a
        ld a,b
        call scale
        add a,64
        ld (iy+0),a
        inc iy
.y:     ld a,0
.c:     ld c,0
        call scale
        ld (iy+0),a
        inc iy
        pop hl
        pop bc
        djnz points
        ret

; lines between two points of the page pts: L, E
lines:  ld h,high pts           ; stripes
        ld b,(hl)
        inc l
        ld c,(hl)
        ld l,e
        ld d,(hl)
        inc l
        ld e,(hl)
        jp plain.seg
lineo:  ld h,high pts           ; outline
        ld b,(hl)
        inc l
        ld c,(hl)
        ld l,e
        ld d,(hl)
        inc l
        ld e,(hl)
        jp noted.seg
; closed polygon: list of points (HL), 255 ends
polys:  ld a,(hl)
        ld (.first+1),a
.n:     ld e,(hl)
        inc hl
        ld a,(hl)
        cp 255
        jr nz,.go
.first: ld a,0
        ld l,e
        ld e,a
        jr lines
.go:    push hl
        ld l,e
        ld e,a
        call lines
        pop hl
        jr .n
polyo:  ld a,(hl)
        ld (.first+1),a
.n:     ld e,(hl)
        inc hl
        ld a,(hl)
        cp 255
        jr nz,.go
.first: ld a,0
        ld l,e
        ld e,a
        jr lineo
.go:    push hl
        ld l,e
        ld e,a
        call lineo
        pop hl
        jr .n

; A = min(255, 2 ^ C * (pic + 1), 2 ^ C * (pics - 1 - pic)): a scene comes out of a point and goes back into it
grow:   ld hl,(pic)
        inc hl
        call .shift
        ld (size),a
        ld hl,(pics)
        ld de,(pic)
        inc de
        or a
        sbc hl,de
        call .shift
        ld hl,size
        cp (hl)
        jr nc,.old
        ld (hl),a
.old:   ld a,(hl)
        ret
.shift: ld b,c
.s:     add hl,hl
        djnz .s
        ld a,h
        or a
        ld a,l
        ret z
        ld a,255
        ret
; A = SIN(A) * C / 256
sinc:   ld h,SIN
        ld l,a
        ld a,(hl)
; A = A * C / 256 with sign
part:   call scale
        sub 64
        ret

; ---- cylinder and ring
cylinder0: call .still          ; as in the first picture
        call cylinder
        jr .go
.still: pop de
        ld hl,(pic)
        push hl
        push de
        ld hl,0
        ld (pic),hl
        ret
.go:    pop hl
        ld (pic),hl
        ret
cylinder: ld a,RECCYL
        ld (points.r+2),a
        ld a,RSCYL
        ld (rs.page+1),a
        ld a,255
        ld (size),a
        ld a,(pic)              ; t = p * 171 / 64: once round in 96 pictures
        ld b,a
        ld c,171
        call umul
        add hl,hl
        ld a,h                  ; p * 171 / 128
        add hl,hl
        ld b,h
        push bc
        ld c,90
        call sinc
        ld (ang_a),a
        pop af
        ld (spin),a
        ld c,26
        call sinc
        ld (ang_b),a
        call axes
        ld hl,vu                ; E = U + U / 2
        ld de,ve
        ld b,3
.e:     ld a,(hl)
        inc hl
        push hl
        ld h,(hl)
        ld l,a
        push hl
        sra h
        rr l
        pop bc
        add hl,bc
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        pop hl
        inc hl
        ld a,e
        cp low (ve + 6)
        jr nz,.e
        call circle
        ; which sides are seen: z of the direction in the middle of a side
        ld b,3
        ld hl,middle
        ld ix,see
.see:   push bc
        ld a,(spin)
        add a,(hl)
        inc hl
        push hl
        call cosine             ; (mc), (ms)
        ld a,(v8z)
        call byc                ; V.z cos
        push hl
        ld a,(w8z)
        call bys
        pop de
        add hl,de
        call seen
        ld (ix+0),a
        call neghl
        call seen
        ld (ix+6),a
        ld a,(v8z)
        call bys
        call neghl
        push hl
        ld a,(w8z)
        call byc
        pop de
        add hl,de
        call seen
        ld (ix+3),a
        call neghl
        call seen
        ld (ix+9),a
        inc ix
        pop hl
        pop bc
        djnz .see
        ld a,(see)              ; once round
        ld (see+12),a
        ; the end that is turned towards the viewer
        ld hl,(ve+4)
        ld a,h
        rlca
        ld a,0
        jr c,.nearA             ; E points towards the viewer: A is near
        ld a,32
.nearA: ld (nearo),a
        call c,neghl            ; |E.z|
        ld de,CAPZ + 1
        or a
        sbc hl,de
        ccf
        sbc a,a                 ; FF: the end is seen
        ld (cap),a
        call reset
        ld ix,see
        ld c,0                  ; C: 2 * number of the side
.side:  ld b,(ix+0)             ; 0 or FF
        ld a,c
        or a
        ld a,(ix-1)
        jr nz,.prev
        ld a,(see+11)
.prev:  push ix                 ; the line routine changes IX
        cp b
        jr z,.nocut             ; between a side that is seen and one that is not: part of the outline
        push bc
        ld l,c
        ld a,c
        add a,32
        ld e,a
        call lineo
        pop bc
.nocut: ld a,b
        or a
        jr z,.dark
        bit 1,c
        jr nz,.dark
        push bc                 ; a cyan side
        call quad
        pop bc
.dark:  ld a,(nearo)
        xor 32
        ld d,a                  ; the far end
        ld a,b
        or a
        jr z,.nofar
        ld a,d
        call .rim
.nofar: ld a,(cap)
        cp b
        jr z,.nonear
        ld a,(nearo)
        call .rim
.nonear: pop ix
        inc ix
        inc c
        inc c
        ld a,c
        cp 24
        jp nz,.side
        ld a,(cap)
        or a
        jp z,filla
        ld hl,ve                ; the pieces of the end
        ld a,(nearo)
        or a
        jr z,.m
        ld de,vn
        call negvec
        ld hl,vn
.m:     call setbase
        ld hl,zero
        ld iy,pts + 64
        ld b,1
        call points
        ld c,2
.piece: push bc
        ld a,(nearo)
        add a,c
        ld l,a
        ld (.p1+1),a
        push af
        call next
        ld e,a
        ld a,(nearo)
        add a,e
        ld e,a
        ld (.p2+1),a
        call lines
        pop af
.p1:    ld l,0
        ld e,64
        call lines
.p2:    ld l,0
        ld e,64
        call lines
        pop bc
        ld a,c
        add a,4
        ld c,a
        cp 26
        jr c,.piece
        jp filla
.rim:   push bc                 ; outline of side C at the end A
        ld b,a
        add a,c
        ld l,a
        call next
        add a,b
        ld e,a
        call lineo
        pop bc
        ret
next:   ld a,c                  ; the corner behind C
        add a,2
        cp 24
        ret nz
        xor a
        ret
quad:   call next               ; the four edges of side C as stripes
        ld b,a
        ld l,c
        ld e,a
        push bc
        call lines
        pop bc
        ld l,b
        ld a,b
        add a,32
        ld e,a
        push bc
        call lines
        pop bc
        ld a,c
        add a,32
        ld l,a
        ld a,b
        add a,32
        ld e,a
        push bc
        call lines
        pop bc
        ld l,c
        ld a,c
        add a,32
        ld e,a
        jp lines
seen:   push hl                 ; A = FF if HL < SEECYL
        ld de,SEECYL
        or a
        sbc hl,de
        add hl,hl
        sbc a,a
        pop hl
        ret

ring:   ld a,RECRING
        ld (points.r+2),a
        ld a,RSRING
        ld (rs.page+1),a
        ld c,4
        call grow
        ld a,(pic)
        ld b,a
        add a,a
        add a,b
        ld (spin),a
        add a,b
        ld (ang_a),a
        ld a,(spin)
        ld c,60
        call sinc
        add a,20
        ld (ang_b),a
        call axes
        ld hl,vu                ; E = U / 4 + U / 8
        ld de,ve
.e:     ld a,(hl)
        inc hl
        push hl
        ld h,(hl)
        ld l,a
        sra h
        rr l
        sra h
        rr l
        ld b,h
        ld c,l
        sra h
        rr l
        add hl,bc
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        pop hl
        inc hl
        ld a,e
        cp low (ve + 6)
        jr nz,.e
        call circle
        call reset
        ld c,0
.o:     push bc
        ld a,0
        call cylinder.rim
        ld a,32
        call cylinder.rim
        pop bc
        push bc
        call .widen
        pop bc
        push bc
        bit 1,c
        call z,quad
        pop bc
        inc c
        inc c
        ld a,c
        cp 24
        jr nz,.o
        jp filla

.widen: ld l,c                  ; where front and back meet, a stripe can lie beside the outline: its columns must reach that far
        ld h,high pts
        ld b,(hl)
        inc l
        ld d,(hl)               ; B, D: point of one circle
        ld a,l
        add a,31
        ld l,a
        ld c,(hl)
        inc l
        ld e,(hl)               ; C, E: of the other one
        ld a,d
        cp e
        jr c,.w1
        ld d,e
        ld e,a
.w1:    ld a,b                  ; D: upper line, E: lower line
        cp c
        jr c,.w2
        ld b,c
        ld c,a
.w2:    ld a,b
        rrca
        rrca
        rrca
        and 31
        ld l,a                  ; first column
        ld a,c
        rrca
        rrca
        rrca
        and 31
        sub l
        inc a
        ld b,a
        ld h,high ranges
.w3:    ld a,d
        cp (hl)
        jr nc,.w4
        ld (hl),a
.w4:    set 5,l
        ld a,e
        cp (hl)
        jr c,.w5
        ld (hl),a
.w5:    res 5,l
        inc l
        djnz .w3
        ret

; 12 points on each of two circles around the ends E and -E of the axis: pts, pts + 32
circle: ld hl,vv+2              ; V and W twice as long, 8 bits
        ld de,v8y
        ld b,2
        call .short
        ld hl,vw
        ld de,w8x
        ld b,3
        call .short
        ld hl,twelve_
        ld ix,ring16
        ld b,3
.q:     push bc
        ld a,(spin)
        add a,(hl)
        inc hl
        push hl
        call cosine
        ; point = V cos + W sin, a quarter further: -V sin + W cos; the other half has the opposite signs
        ld a,(w8x)
        call bys
        call .both
        ld a,(w8x)
        call byc
        call .quarter
        inc ix
        inc ix
        ld a,(v8y)
        call byc
        push hl
        ld a,(w8y)
        call bys
        pop de
        add hl,de
        call .both
        ld a,(v8y)
        call bys
        call neghl
        push hl
        ld a,(w8y)
        call byc
        pop de
        add hl,de
        call .quarter
        inc ix
        inc ix
        ld a,(v8z)
        call byc
        push hl
        ld a,(w8z)
        call bys
        pop de
        add hl,de
        call .both
        ld a,(v8z)
        call bys
        call neghl
        push hl
        ld a,(w8z)
        call byc
        pop de
        add hl,de
        call .quarter
        inc ix
        inc ix
        pop hl
        pop bc
        dec b
        jp nz,.q
        ld hl,ve
        call setbase
        ld hl,ring16
        ld iy,pts
        ld b,12
        call points
        ld hl,ve
        ld de,vn
        call negvec
        ld hl,vn
        call setbase
        ld hl,ring16
        ld iy,pts + 32
        ld b,12
        jp points
.both:  ld (ix+0),l             ; points i and i + 6
        ld (ix+1),h
        call neghl
        ld (ix+36),l
        ld (ix+37),h
        ret
.quarter: ld (ix+18),l          ; points i + 3 and i + 9
        ld (ix+19),h
        call neghl
        ld (ix+54),l
        ld (ix+55),h
        ret
.short: ld a,(hl)
        inc hl
        push hl
        ld h,(hl)
        ld l,a
        add hl,hl
        push bc
        ld bc,128
        add hl,bc
        pop bc
        ld a,h
        ld (de),a
        inc de
        pop hl
        inc hl
        djnz .short
        ret
; angle A: sine and cosine times radius, size and sign apart
cosine: ld c,a
        call rs
        ld (ms),a
        ld a,b
        ld (ms+1),a
        ld a,c
        add a,64
        call rs
        ld (mc),a
        ld a,b
        ld (mc+1),a
        ret
rs:     ld l,a
        rlca
        sbc a,a
        ld b,a                  ; FF: negative
.page:  ld h,RSCYL
        ld a,(hl)
        ret
bys:    ld hl,(ms)              ; HL = A * sine
        jr byc.go
byc:    ld hl,(mc)
.go:    ld c,l
        or a
        jp p,.p
        neg
        dec h                   ; turn the sign: 0 -> FF, FF -> FE
.p:     ld b,a
        ld a,h
        push af
        call umul
        pop af
        rrca
        ret nc
        jp neghl

; ---- ribbon
ribbon: ld c,3
        call grow
        ld c,56                 ; half the width of the ribbon
        call umul_ac
        ld (.w+1),a
        ld a,255
        ld (size),a
        ld a,(pic)
        ld b,a
        add a,a
        ld (.t2+1),a            ; 2 p
        add a,a
        ld (.t3+1),a            ; 4 p
        sub b
        neg
        ld (.t1+1),a            ; -3 p
        ld ix,strips
        ld b,29
.i:     push bc
.t1:    ld a,0
        ld l,a
        add a,5
        ld (.t1+1),a
        ld h,WAVE1
        ld e,(hl)
.t2:    ld a,0
        ld l,a
        add a,9
        ld (.t2+1),a
        ld h,WAVE2
        ld a,(hl)
        add a,e
        add a,64
        push af                 ; the middle
.t3:    ld a,0
        ld l,a
        add a,7
        ld (.t3+1),a
        ld h,SIN
        ld a,(hl)
.w:     ld c,0
        call scale
        sub 64
        ld c,a
        pop de                  ; D: middle, C: half the width here
        ld h,K154
        ld l,c
        ld a,(hl)
        ld (.w154+1),a
        inc h
        ld b,(hl)               ; a fifth of the width
        push ix
        pop hl
        ld e,40
        ld a,d
        sub c
        ld (hl),a
        ld a,l
        add a,e
        ld l,a
        ld a,d
.w154:  sub 0
        ld (hl),a
        ld a,l
        add a,e
        ld l,a
        ld a,d
        sub b
        ld (hl),a
        ld a,l
        add a,e
        ld l,a
        ld a,d
        add a,b
        ld (hl),a
        ld a,l
        add a,e
        ld l,a
        ld a,(.w154+1)
        add a,d
        ld (hl),a
        ld a,l
        add a,e
        ld l,a
        ld a,d
        add a,c
        ld (hl),a
        inc ixl
        pop bc
        dec b
        jp nz,.i
        ld ix,strips
        ld h,SB >> 8
        call ribs
        ld ix,strips + 200
        ld h,SB >> 8
        call ribs
        ld ix,strips + 40
        ld h,CB >> 8
        call ribs
        ld ix,strips + 80
        ld h,CB >> 8
        call ribs
        ld ix,strips + 120
        ld h,CB >> 8
        call ribs
        ld ix,strips + 160
        ld h,CB >> 8
        call ribs
        ld hl,strips            ; for every column: the highest and lowest line of the upper and of the lower side
        ld de,strips + 200
        ld ix,ranges + 2
        ld a,(de)
        cp (hl)
        call .order
        ld b,28
.side:  push bc
        ld a,(.up+1)            ; the values at its left border
        ld (.lu+1),a
        ld a,(.down+1)
        ld (.ld_+1),a
        ld a,(.turned+1)
        ld (.lt+1),a
        inc l
        inc e
        ld a,(de)
        cp (hl)
        call .order
.up:    ld b,0
.lu:    ld a,0
        cp b
        jr c,.s1
        ld c,b
        ld b,a
        ld a,c
.s1:    ld (ix+0),a             ; A <= B
        ld (ix+UPHI),b
.down:  ld b,0
.ld_:   ld a,0
        cp b
        jr c,.s2
        ld c,b
        ld b,a
        ld a,c
.s2:    ld (ix+LOLO),a
        ld (ix+LOHI),b
.turned: ld a,0
.lt:    cp 0
        jr z,.s3
        ld (ix+LOLO),0          ; the sides cross here: no inner cells
.s3:    inc ixl
        pop bc
        djnz .side
        ld a,16
        ld (left),a
        ld a,240
        ld (right),a
        ld a,2
        ld (col0),a
        ld a,30
        ld (col1),a
        jp fillc
.order: ld b,(hl)               ; the upper and the lower one of (HL), (DE)
        ld a,(de)
        ld c,0
        jr nc,.o1
        ld c,b
        ld b,a
        ld a,c
        ld c,1
.o1:    push hl
        ld hl,.down+1
        ld (hl),a
        ld hl,.up+1
        ld (hl),b
        ld hl,.turned+1
        ld (hl),c
        pop hl
        ret

; a line through the values (IX), one every 8 dots, 32 columns: stripes
ribs:   ld a,14                 ; the ribbon has 28 columns, 2 to 29
        ld (strips_.n+1),a
        inc h
        jr strips_.any
strips_: ld a,16
        ld (.n+1),a
        ld h,CB >> 8
.any:   ld d,(ix+0)
.n:     ld b,16
.c:     inc ixl
        ld l,d
        ld a,(ix+0)
        ld e,a
        sub d
        call fragment
        ld d,e
        inc ixl
        ld a,d
        or 128
        ld l,a
        ld a,(ix+0)
        ld e,a
        sub d
        call fragment
        ld d,e
        inc h
        djnz .c
        ret
; ---- tunnel: seven rings with eight corners, from near to far
tunnel: ld a,(pic)
        ld l,a
        ld h,PATHX
        ld a,(hl)
        ld (.x0+1),a
        inc h
        ld a,(hl)
        ld (.y0+1),a
        ld a,l                  ; k = p / 6, and what is left
        ld b,-1
.six:   inc b
        sub 6
        jr nc,.six
        add a,6
        add a,a
        add a,a
        neg
        add a,23
        ld (.z+1),a             ; 23 - 4 (p mod 6)
        ld a,b
        ld (.k+1),a
        inc a
        add a,a
        ld b,a
        add a,a
        add a,b
        ld (.t+1),a             ; (k + 1) * 6
        ld b,7
.ring:  push bc
.z:     ld a,0
        ld l,a
        add a,24
        ld (.z+1),a
        ld h,RADIUS
        ld a,(hl)
        ld (.r+1),a
        ld l,a
        inc h                   ; RADIUSA: * 0.71
        ld a,(hl)
        ld (.a+1),a
.t:     ld a,0
        ld l,a
        add a,6
        ld (.t+1),a
        ld h,PATHX
        ld a,(hl)
.x0:    sub 0
        push hl
        ld de,128
        ld hl,xs
        ld bc,8 * 256 + 248
        call .five
        pop hl
        ld h,PATHY
        ld a,(hl)
.y0:    sub 0
        ld de,56
        ld hl,ys
        ld bc,GROUND
        call .five
        ld hl,eight
        ld de,pts
        ld b,8
.p:     push bc
        ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld h,high xs
        ld l,c
        ld c,(hl)
        ld l,a
        ld a,(hl)
        ex de,hl
        ld (hl),c
        inc l
        ld (hl),a
        inc l
        ex de,hl
        pop hl
        pop bc
        djnz .p
        ld hl,eightp
        call polys
        pop bc
        djnz .ring
.k:     ld a,0
        rrca
        jr nc,.even
        ld hl,CB + 128          ; the ring in which we are changes its colour: first line of the columns 1 to 30
        ld de,128
        ld b,30
.odd:   ld a,(hl)
        cpl
        ld (hl),a
        add hl,de
        djnz .odd
.even:  ld hl,(pics)            ; the window opens at the start and closes at the end
        ld de,(pic)
        or a
        sbc hl,de
        dec hl                  ; n - 1 - p
        or a
        sbc hl,de
        add hl,de
        jr c,.near
        ex de,hl
.near:  ld a,h
        or a
        jr nz,.open
        ld a,l
        cp 9
        jr nc,.open
        ld c,1
        call window
.open:  ld de,1 * 256 + 31
        ld bc,14
        jp fillf
; middle DE + 2 A * radius / 256, and five values around it, kept between B and C, to (HL): -r, -a, 0, a, r
.five: ld (.lo+1),bc
        push hl
        push de
        ld b,a
        ld a,(.r+1)
        ld c,a
        ld a,b
        or a
        push af
        jp p,.sp
        neg
        ld b,a
.sp:    call umul
        add hl,hl
        ld de,128
        add hl,de               ; at most 2 * 124 * 255
        sbc a,a
        and 1
        ld l,h
        ld h,a
        pop af
        call m,neghl
        pop de
        add hl,de
        ex de,hl                ; DE: middle of the ring
        pop ix
.r:     ld a,0
        call .pair
        ld (ix+0),b
        ld (ix+4),c
.a:     ld a,0
        call .pair
        ld (ix+1),b
        ld (ix+3),c
        ex de,hl
        call .clip
        ld (ix+2),a
        ret
.pair:  ld c,a                  ; B: DE - A, C: DE + A
        ld b,0
        ld h,d
        ld l,e
        or a
        sbc hl,bc
        call .clip
        push af
        ld h,d
        ld l,e
        add hl,bc
        call .clip
        ld c,a
        pop af
        ld b,a
        ret
.clip:  bit 7,h
        jr nz,.min
        ld a,h
        or a
        jr nz,.max
        ld a,(.lo+1)
        cp l                    ; the upper limit
        ret c
        ld a,(.lo+2)
        cp l
        ret nc
        ld a,l
        ret
.max:   ld a,(.lo+1)
        ret
.min:   ld a,(.lo+2)
        ret
.lo:    ld bc,0

; ---- hills of data: seven rows from near to far; what is behind a hill is not seen
hills:  ld hl,(pics)            ; height: 8 p, 8 (n - 1 - p), 255
        ld de,(pic)
        or a
        sbc hl,de
        dec hl
        push hl
        ld a,h
        or a
        jr nz,.noclose
        ld a,l
        cp 9
        jr nc,.noclose
        ld c,0
        call window
        jr .w2
.noclose: ld hl,(pic)
        ld a,h
        or a
        jr nz,.w2
        ld a,l
        cp 2
        jr nc,.w2
        ld a,16                 ; the whole window, on both screens
        ld c,0
        call window
.w2:    pop hl
        ld c,3
        call grow.shift
        ld (size),a
        ld hl,(pic)
        call grow.shift
        ld hl,size
        cp (hl)
        jr c,.h
        ld a,(hl)
.h:     ld (.height+1),a
        ld hl,(pic)             ; 4 p = 20 k + f
        add hl,hl
        add hl,hl
        ld de,20
        ld b,-1
.div:   inc b
        or a
        sbc hl,de
        jr nc,.div
        ld a,b
        ld (.k+1),a
        ld a,l                  ; f - 20
        neg
        dec a
        ld (.z+1),a             ; 19 - f
        ld a,b                  ; 53 k + 128
        ld h,a
        add a,a
        add a,h
        add a,a
        add a,a
        add a,h
        add a,a
        add a,a
        add a,h
        add a,128
        ld (.x+1),a
        ld hl,low_
        ld a,GROUND
        ld b,17
.l:     ld (hl),a
        inc l
        djnz .l
        ld b,ROWS
.row:   push bc
.z:     ld a,0
        ld l,a
        add a,20
        ld (.z+1),a
        ld h,ZRADIUS
        ld a,l
        srl a
        srl a
        add a,5
        ld (.dx+1),a
        ld b,a
        ld a,(hl)
        ld c,a
        add a,24
        ld (.base+1),a
        push bc
.height: ld a,0
        call umul_ac
        ld l,a
        ld h,LOG
        ld a,(hl)
        ld (.lg+1),a
        pop bc
.x:     ld a,0
        ld c,a
        add a,53
        ld (.x+1),a
        ld a,b
        add a,a
        add a,a
        add a,a
        ld d,a
        ld a,c
        sub d
        ld e,a                  ; X
        ld ix,low_
        ld b,17
        ld h,HEIGHTS
.pt:    ld l,e
        ld a,e
.dx:    add a,0
        ld e,a
        ld a,(hl)
.lg:    add a,0
        ld d,0
        jr nc,.none
        ld l,a
        inc h                   ; EXP
        ld d,(hl)
        dec h
.none:
.base:  ld a,0
        sub d
        jr c,.top
        cp 4
        jr nc,.vis
.top:   ld a,4
.vis:   cp (ix+0)
        jr nc,.hidden
        ld (ix+0),a
.hidden: inc ixl
        djnz .pt
        pop bc
        ld a,b                  ; the sky is always blue: the last row only counts if yellow lies in front of it
        dec a
        jr nz,.draw
.k:     ld a,0
        add a,ROWS - 1
        rrca
        jr c,.done
.draw:  push bc
        call strip16
        pop bc
        djnz .row
.done:  ld de,32
        ld bc,3 * 256 + 14
        ld hl,(pic)             ; the first two pictures: also the sky, where the tunnel was
        ld a,h
        or a
        jp nz,fillf
        ld a,l
        cp 2
        jp nc,fillf
        ld b,0
        jp fillf
umul_ac: ld b,a                 ; A = A * C / 256, rounded, as in mr
        call umul
        sla l
        ld a,h
        adc a,0
        ret
; a line through (low_), one value every 16 dots
strip16: ld hl,low_
        ld ix,strips
        ld a,(hl)
        inc l
        ld b,16
.s:     ld (ix+0),a
        ld c,(hl)
        inc l
        add a,c
        rra
        ld (ix+1),a
        ld a,c
        inc ixl
        inc ixl
        djnz .s
        ld (ix+0),a
        ld ix,strips
        jp strips_

; ---- cassette
tape:   ld a,RECTAPE
        ld (points.r+2),a
        ld c,4
        call grow
        ld a,(pic)
        ld b,a
        add a,a
        add a,b
        push af
        add a,b
        ld (spin),a
        pop af
        ld c,70
        call sinc
        ld (ang_a),a
        ld a,(spin)
        ld c,34
        call sinc
        ld (ang_b),a
        call axes
        ld hl,vw                ; the front and the back
        ld a,-10
        ld de,wf
        call mulvec
        ld hl,wf
        ld de,wb
        call negvec
        ld ix,sizes             ; parts of the axes that the corners need, each with both signs
        ld de,parts
.s:     ld a,(ix+0)
        or a
        jr z,.sizes
        ld l,(ix+1)
        ld h,high vu
        inc ix
        inc ix
        call mulneg
        jr .s
.sizes: ld a,(spin)             ; the reels: three corners and their opposites
        ld b,2
        ld de,turns
.t:     push bc
        push af
        push de
        ld l,a
        ld h,SIN22
        ld a,(hl)
        push hl
        ld hl,vu
        call mulvec             ; U sin
        pop hl
        ld a,l
        add a,64
        ld l,a
        ld a,(hl)
        ld hl,vv
        ld de,sum
        call mulvec             ; V cos
        pop hl
        push hl
        ld de,sum
        call addvec
        pop hl
        push hl
        ld de,12
        ex de,hl
        add hl,de
        ex de,hl
        call negvec
        pop hl
        ld de,6
        add hl,de
        ex de,hl
        pop af
        add a,64
        pop bc
        djnz .t
        call reset
        ld hl,wf                ; the corners on the front
        call setbase
        ld hl,corners
        ld iy,pts
        ld b,CORNERS
        call pairs
        ld hl,parts + PART28    ; the reels
        call .reel
        ld hl,parts + PART28 + 6
        call .reel
        ld hl,wb                ; the back: only the corners of the side and of the edge that are seen
        call setbase
        ld hl,(vu+4)
        ld de,back_u
        ld bc,poly_u
        ld iy,pts + 64
        call .face
        ld hl,(vv+4)
        ld de,back_v
        ld bc,poly_v
        ld iy,pts + 68
        call .face
        ld hl,poly_body
        call polyo
        ld hl,poly_c
.p:     push hl
        call polys
        pop hl
.end:   ld a,(hl)
        inc hl
        inc a
        jr nz,.end
        ld a,(hl)
        inc a
        jr nz,.p
        jp filla
.reel:  ld de,sum               ; six points around part (HL) of U, on the front
        ld bc,6
        ldir
        ld hl,sum
        ld de,wf
        call addvec
        ld hl,sum
        call setbase
        ld hl,turns
        ld b,4
        jp points
; HL: z of an axis, DE: two corners for its positive end, two for its negative end, BC: the polygons
.face:  bit 7,h
        jr nz,.fp               ; the positive end points towards the viewer
        call neghl
        inc de
        inc de
        inc de
        inc de
        inc bc                  ; 5 bytes
        inc bc
        inc bc
        inc bc
        inc bc
.fp:    push de
        ld de,3000              ; the camera is not infinitely far away
        add hl,de
        pop de
        bit 7,h
        ret z
        push bc
        ex de,hl
        ld b,2
        call pairs
        pop hl
        jp polyo
; B points: pairs of offsets (HL) in the page parts, added
pairs:  push bc
        ld e,(hl)
        inc hl
        ld c,(hl)
        inc hl
        push hl
        ld l,c
        ld h,high parts
        ld d,h
        ld ix,sum
        DUP 3
        ld a,(de)
        add a,(hl)
        ld (ix+0),a
        inc e
        inc l
        ld a,(de)
        adc a,(hl)
        ld (ix+1),a
        inc e
        inc l
        inc ixl
        inc ixl
        EDUP
        ld hl,sum
        ld b,1
        call points
        pop hl
        pop bc
        djnz pairs
        ret
mulneg: push de                 ; (DE) = (HL) * A / 64, and behind it the same with the other sign; DE: behind both
        call mulvec
        pop hl
        push hl
        ld d,h
        ld a,l
        add a,6
        ld e,a
        call negvec
        pop hl
        ld de,12
        add hl,de
        ex de,hl
        ret
        INCLUDE "tape.inc"
; (DE) = 4 * ((HL) * A / 256), three numbers
mulvec: ld (.n+1),a
        ld b,3
.c:     push bc
        ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        push de
        or c
        ld l,a
        ld h,a
        jr z,.zero
        pop de
        pop hl
        push hl
        push de
        dec hl
        ld a,(hl)
.n:     ld b,0
        push af
        xor b
        ld (.sign+1),a
        pop af
        ld h,a
        ld l,c
        or a
        call m,neghl
        ld a,b
        or a
        jp p,.pos
        neg
        ld b,a
.pos:   push hl
        push bc
        ld c,l
        call umul               ; low byte
        ld a,h
        pop bc
        pop de
        ld c,d
        push af
        call umul
        pop af
        add a,l
        ld l,a
        jr nc,.nc
        inc h
.nc:    add hl,hl
        add hl,hl
.sign:  ld a,0
        or a
        call m,neghl
.zero:  pop de
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        pop hl
        pop bc
        djnz .c
        ret

; ---- cube: the opening's square seen from the front turns. A fill routine of its own, for shapes without dents, makes it faster
cube0:  call cylinder0.still
        call cube1
        jp cylinder0.go
cube2:  ld c,4                  ; it comes out of a point
        ld hl,(pic)
        inc hl
        call grow.shift
        ld (size_c),a
        jr cube
cube1:  ld a,255
        ld (size_c),a
cube:   ld a,CUBECOL
        ld (col0),a
        ld a,CUBECOL + 16
        ld (col1),a
        ld a,RECCUBE
        ld (points.r+2),a
        ld a,(size_c)
        ld (size),a
        ld a,(pic)              ; 3 p, and a sine of 2 p
        ld b,a
        add a,a
        ld c,a
        add a,b
        ld (ang_a),a
        ld a,c
        ld c,52
        call sinc
        ld (ang_b),a
        call axes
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

        call reset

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
        jp fillc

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

; the outline: points (HL) in a circle, 255 ends. For every column the highest and lowest line of the upper and of the lower side is noted
outline:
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

PF      EQU pts                 ; points of the cube, six each
PA      EQU PF + 12
PB      EQU PA + 12
PT0     EQU PB + 12 - 2         ; its first and last point are F0 and B0, they are not needed twice
PT1     EQU PT0 + 12
twelve_: DB 0,21,43
middle: DB 11,32,53
eight:  DB low (xs + 4),low (ys + 2),low (xs + 3),low (ys + 3),low (xs + 2),low (ys + 4),low (xs + 1),low (ys + 3)
        DB low (xs + 0),low (ys + 2),low (xs + 1),low (ys + 1),low (xs + 2),low (ys + 0),low (xs + 3),low (ys + 1)
eightp: DB 0,2,4,6,8,10,12,14,255
zero:   DS 6
        ALIGN 256
strips: DS 256
parts:  DS 144
xs:     DS 7
ys:     DS 7
low_:   DS 17
        ALIGN 128
ring16: DS 96
see:    DS 17
sum:    DS 6
        ALIGN 128
vu:     DS 6
vv:     DS 6
vw:     DS 6
ve:     DS 6
vn:     DS 6
wf:     DS 6
wb:     DS 6
turns:  DS 36
        ALIGN 128
listv:  DS 36
listu:  DS 36
v8y:    DB 0
v8z:    DB 0
w8x:    DB 0
w8y:    DB 0
w8z:    DB 0
mc:     DW 0
ms:     DW 0
spin:   DB 0
size:   DB 255
size_c: DB 255
nearo:  DB 0
cap:    DB 0
ang_a:  DB 0
ang_b:  DB 0
ca:     DB 0
sa:     DB 0
cb:     DB 0
sb:     DB 0
see_u:  DB 0
see_w:  DB 0
see_v:  DB 0
