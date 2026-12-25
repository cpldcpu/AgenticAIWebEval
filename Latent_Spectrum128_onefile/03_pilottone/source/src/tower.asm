; ---- tower: a square bar that is twisted. Every line is one of 64 prepared rows of 16 bytes (TROWS).
; In the left half a dot is set where the left side is, in the right half where the right side is; so the colours of a row of cells are attributes
tower:  ld hl,(pics)            ; height: 40 + 2 p, 4 (n - 1 - p), 96, in rows of cells
        ld de,(pic)
        or a
        sbc hl,de
        dec hl
        ld (.rest+1),hl
        add hl,hl
        add hl,hl
        ld a,h
        or a
        jr nz,.h96
        ld a,l
        cp 96
        jr c,.h1
.h96:   ld a,96
.h1:    ld c,a
        ex de,hl                ; p
        add hl,hl
        ld de,40
        add hl,de
        ld a,h
        or a
        jr nz,.h2
        ld a,l
        cp c
        jr nc,.h2
        ld c,a
.h2:    ld a,c
        rrca
        rrca
        rrca
        and 31
        ld b,a                  ; rows above and below the middle
        ld a,12
        sub b
        ld (.top+1),a
        ld a,12
        add a,b
        ld (.bottom+1),a
        ld hl,(pic)             ; twist: p, 2 (n - 1 - p), 127; nothing before picture 24
        ld de,-24
        add hl,de
        ld de,0
        ld c,0
        jr nc,.still
        ex de,hl                ; DE = p - 24
        ld c,127
        ld hl,(pic)
        ld a,h
        or a
        jr nz,.a1
        ld a,l
        cp c
        jr nc,.a1
        ld c,a
.a1:
.rest:  ld hl,0
        add hl,hl
        ld a,h
        or a
        jr nz,.still
        ld a,l
        cp c
        jr nc,.still
        ld c,a
.still: ld a,c
        ld (.amp+1),a
        ld h,d
        ld l,e
        add hl,hl
        add hl,de               ; 3 (p - 24)
        ld de,4096 + 32
        add hl,de
        ld (.turn+1),hl
        ld a,(pic)
        add a,a
        add a,a
        ld (.phase+1),a
        ld a,(hidden)
        rlca
        call c,bank7
        xor a
.row:   ld (column),a
        ld b,a
        ld c,8
        call cell0              ; DE: bitmap, HL: attributes
        ld a,b
.top:   cp 0
        jp c,.black
.bottom: cp 0
        jp nc,.black
        ld (.at+1),hl
        ld (.scr+1),de
        ; the side: angle of line 4 / 64
        ld a,b
        add a,a
        add a,a
        add a,a
        ld (.y+1),a
        add a,4
        call .angle
        push hl
        add hl,hl
        add hl,hl
        ld c,h                  ; q
        pop de
        ld a,e                  ; angle - 64 q = low six bits; keep angle - that
        and 63
        ld b,a
        ld a,e
        sub b
        ld e,a
        ld (.q+1),de
        ld a,(column)
        inc a
        rrca
        add a,c
        rrca                    ; colour of the left side
        ld de,2 * 256 + 5       ; D: left, E: right
        jr nc,.red
        ld de,5 * 256 + 2
.red:   ld (.cols+1),de
        ld de,$0080             ; D: largest left edge, E: smallest right edge
        ld (.edge+1),de
        ld b,4
.pair:  push bc
.y:     ld a,0                  ; two lines share an angle
        ld c,a
        add a,2
        ld (.y+1),a
        ld a,c
        call .angle
.q:     ld de,0
        or a
        sbc hl,de
        jr nc,.pos
        ld l,0
        jr .t
.pos:   ld a,h
        or a
        ld a,63
        jr nz,.max
        cp l
        jr nc,.t
.max:   ld l,63
.t:     ld a,l
        ld h,TLEFT
        ld c,(hl)
        set 6,l
        ld b,(hl)
        res 6,l
.edge:  ld de,0
        ld a,c
        cp d
        jr c,.e1
        ld d,a
.e1:    ld a,b
        cp e
        jr nc,.e2
        ld e,a
.e2:    ld (.edge+1),de
        ld a,l
        rlca
        rlca
        rlca
        rlca
        ld l,a
        and 15
        add a,high TROWS
        ld h,a
        ld a,l
        and $F0
        ld l,a
        push hl
.scr:   ld de,0
        ld a,d
        inc a
        ld (.scr2+2),a
        inc a
        ld (.scr+2),a
        ld a,e
        ld (.scr2+1),a
        DUP 16
        ldi
        EDUP
        pop hl
.scr2:  ld de,0
        DUP 16
        ldi
        EDUP
        pop bc
        dec b
        jp nz,.pair
.at:    ld hl,0                 ; attributes: beside the bar black, on its inside the other colour
.cols:  ld bc,0                 ; B: left, C: right
        ld de,(.edge+1)
        ld a,d                  ; cells in which the left edge lies
        add a,7
        rrca
        rrca
        rrca
        and 31
        ld d,a
        ld a,c
        add a,a
        add a,a
        add a,a
        or b
        ld (.in1+1),a           ; ink left, paper right
        xor a
.left:  cp d
        ld (hl),b
        jr c,.l1
.in1:   ld (hl),0
.l1:    inc l
        inc a
        cp 8
        jr nz,.left
        ld a,e
        rrca
        rrca
        rrca
        and 31
        ld e,a                  ; first cell in which the right edge lies
        ld a,b
        add a,a
        add a,a
        add a,a
        or c
        ld (.in2+1),a
        ld a,8
.right: cp e
        ld (hl),c
        jr nc,.r1
.in2:   ld (hl),0
.r1:    inc l
        inc a
        cp 16
        jr nz,.right
        jr .next
.black: ld b,16
        xor a
.b:     ld (hl),a
        inc l
        djnz .b
.next:  ld a,(column)
        inc a
        cp 24
        jp nz,.row
        jp bank4
.angle:
.phase: add a,0                 ; HL = turn + SIN(A + phase) * amp / 256
        ld l,a
        ld h,SIN
        ld a,(hl)
.amp:   ld c,0
        call scale
        sub 64
        ld e,a
        rlca
        sbc a,a
        ld d,a
.turn:  ld hl,0
        add hl,de
        ret
; row B of the whole screen, column C
cell0:  ld a,b
        jp cell.any
