; What happens after the lines, while the beam is below the picture; and the change from live pictures to lines. Bank 5: nobody waits for it there
; ---- records: 11 registers of the AY, position of the stripes, lines of the border, a column of a text
; before the picture, always in the same time: everything is read, music and position are used at once
open_pre: ld a,(rec_bank)
        or $10
        ld bc,PAGING
        out (c),a
        ld hl,(rec_at)
        ld de,$FFBF
        ld c,$FD
        xor a
.ay:    ld b,d
        out (c),a
        ld b,e
        inc b
        outi
        inc a
        cp 11
        jr nz,.ay
        ld e,(hl)               ; stripes
        inc hl
        ld d,high BELT
        ld (belt_at),de
        ld de,op
        ldi
        ldi
        ldi
        ldi
        ret
; behind the picture
open_ops: xor a
        out ($FE),a
        ld a,(op)               ; border: four lines
        cp 127
        jr z,.noveil
        ld c,0
        rlca
        jr nc,.black
        ld c,7
.black: srl a                   ; without bit 7
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,VEIL
        add hl,de
        DUP 4
        ld (hl),c
        inc hl
        EDUP
.noveil: ld hl,(rec_count)
        dec hl
        ld a,h
        or l
        jr z,.last
        ld (rec_count),hl
        ld hl,(rec_at)
        ld bc,16
        add hl,bc
        ld (rec_at),hl
        jr .strip
.last:  ld hl,(chain)
        ld a,h
        or a
        jr z,.strip
        ld (handler),hl
.strip: ld a,$17
        ld bc,PAGING
        out (c),a
        ld de,(op + 1)          ; E: column, D: pattern
        ld a,(op + 3)
        ld c,a                  ; row
        ld a,e
        cp 254
        jp z,.row
        ret nc
        ld l,d                  ; pattern: 32 bytes
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        add a,high STRIPS
        ld h,a
        push hl
        ld a,c                  ; address of the column
        and $18
        ld h,a
        ld a,e
        and $80
        or $40
        or h
        ld h,a
        ld a,c
        rrca
        rrca
        rrca
        and $E0
        ld l,a
        ld a,e
        and 31
        or l
        ld l,a
        pop de
        ld c,4
.cell:  DUP 7
        ld a,(de)
        ld (hl),a
        inc e
        inc h
        EDUP
        ld a,(de)
        ld (hl),a
        inc e
        ld a,l
        add a,32
        ld l,a
        jr c,.third
        ld a,h
        sub 7
        ld h,a
        dec c
        jr nz,.cell
        ret
.third: inc h
        dec c
        jr nz,.cell
        ret


.row:   ld l,d                  ; one row of cells of both screens gets its colour
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        add a,$58
        ld h,a
        ld a,(rowA)
        call .thirtytwo
        set 7,h
        ld a,(rowB)
.thirtytwo: push hl
        DUP 31
        ld (hl),a
        inc l
        EDUP
        ld (hl),a
        pop hl
        ret

; ---- films
film_ops: ld a,(film_bank)
        or $10
        ld bc,PAGING
        out (c),a
        ld hl,(ops)
        ld de,op
        ld bc,11
        ldir
        ld a,$17
        ld bc,PAGING
        out (c),a
        ld a,(op + 8)           ; which lines are set, the others are cleared
        ld (.sets+1),a
        ld hl,op + 4
        ld b,4
.c:     ld a,(hl)
        inc hl
        push hl
        push bc
.sets:  ld c,0
        rrc c
        push af
        ld a,c
        ld (.sets+1),a
        pop af
        inc a
        jr z,.n
        dec a
        bit 7,c
        call lineop
.n:     pop bc
        pop hl
        djnz .c
        ld a,(op)
        inc a
        call nz,edge
        ld hl,(film_count)
        dec hl
        ld a,h
        or l
        jr z,.last
        ld (film_count),hl
        ld hl,(film_at)
        ld de,32
        add hl,de
        ld (film_at),hl
        jp play
.last:  ld hl,(chain)
        ld a,h
        or a
        jp z,play
        ld (handler),hl
        jp play
; line A on both screens: NZ set from the left to the right edge, Z cleared
lineop: push af
        ld e,a
        and 7
        ld d,a
        ld a,e
        rrca
        rrca
        rrca
        and $18
        or d
        or $40
        ld h,a
        ld a,e
        add a,a
        add a,a
        and $E0
        ld l,a
        pop af
        jr nz,.set
        call .zero
        set 7,h
.zero:  xor a
        push hl
        DUP 31
        ld (hl),a
        inc l
        EDUP
        ld (hl),a
        pop hl
        ret
.set:   push hl
        call .ones
        pop hl
        set 7,h
.ones:  ld a,(op + 9)           ; left edge
        ld d,a
        rrca
        rrca
        rrca
        and 31
        ld e,a
        add a,l
        ld l,a
        ld a,d
        and 7
        ld b,a
        ld a,$FF
        jr z,.l0
.l1:    srl a
        djnz .l1
.l0:    ld c,a
        ld a,(op + 10)          ; right edge; 0: 256
        ld d,a
        dec a
        rrca
        rrca
        rrca
        and 31
        sub e
        ld b,a                  ; cells between the first and the last one, and the last one
        ld (hl),c
        ld a,$FF
.o:     inc l
        ld (hl),a
        djnz .o
        ld a,d
        neg
        and 7
        ret z
        ld b,a
        ld a,$FF
.r1:    add a,a
        djnz .r1
        ld (hl),a
        ret
; one column of cells on both screens: lines (op + 2) to + (op + 3) get the mask
edge:   ld a,(op + 2)
        ld e,a
        ld a,(op + 3)
        ld d,a
        call .half
        ld a,(op + 2)
        ld e,a
        ld a,(op + 3)
        ld d,a
        ld a,e
        call .address
        set 7,h
        jr .go
.half:  ld a,e
        call .address
.go:    ld a,e                  ; lines before the first whole cell
        and 7
        jr z,.whole
        ld b,a
        ld a,8
        sub b
        cp d
        jr c,.few
        ld a,d
.few:   ld b,a
        ld a,d
        sub b
        ld d,a
.a:     ld (hl),c
        inc h
        djnz .a
        ld a,h
        and 7
        call z,.next
.whole: ld a,d
        rrca
        rrca
        rrca
        and 31
        jr z,.rest
        ld b,a
.w:     DUP 8
        ld (hl),c
        inc h
        EDUP
        ld a,l
        add a,32
        ld l,a
        jr c,.w1
        ld a,h
        sub 8
        ld h,a
.w1:    djnz .w
.rest:  ld a,d
        and 7
        ret z
        ld b,a
.r:     ld (hl),c
        inc h
        djnz .r
        ret
.next:  ld a,l
        add a,32
        ld l,a
        ret c
        ld a,h
        sub 8
        ld h,a
        ret
.address: ld l,a                ; HL: line A, column (op); C: mask
        and 7
        ld h,a
        ld a,l
        rrca
        rrca
        rrca
        and $18
        or h
        or $40
        ld h,a
        ld a,l
        add a,a
        add a,a
        and $E0
        ld l,a
        ld a,(op)
        add a,l
        ld l,a
        ld a,(op + 1)
        ld c,a
        ret
op:     DS 11

; ---- from live pictures to lines
; both screens: a black cell gets no dots and the colour of its screen; then the hidden screen is made solid
clean:  ld a,7
        call setbank
        ld h,$58
        ld a,(lineA)
        and 7
        call .screen
        ld h,$D8
        ld a,(lineA)
        ld hl,lineB
        xor (hl)
        and 7
        ld h,$D8
        call .screen
        ld a,(hidden)
        jr solid
.screen: ld (.colour+1),a
        ld l,0
.cell:  ld a,(hl)
        or a
        jr nz,.n
        push hl
        ld a,h                  ; its bitmap
        and $83
        ld d,a
        and 3
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,d
        and $80
        or $40
        or e
        ld h,a
        xor a
        DUP 7
        ld (hl),a
        inc h
        EDUP
        ld (hl),a
        pop hl
.colour: ld (hl),0
.n:     inc l
        jr nz,.cell
        inc h
        ld a,h
        and $7F
        cp $5B
        jr nz,.cell
        ret
; the screen that was shown while the other one was made solid: now lines hide the change
solidX: ld a,7
        call setbank
        ld a,(hidden)
        xor $80
solid:  or $18                  ; $40: screen 5, $C0: screen 7; every inner cell becomes solid, every cell gets the colour of its screen
        ld h,a
        rlca
        ld a,(lineA)
        jr nc,.first
        ld a,(lineB)
        ld l,a
        ld a,(lineA)
        xor l
.first: and 7
        ld (.colour+1),a
        ld (.colour2+1),a
        ld b,a
        add a,a
        add a,a
        add a,a
        or b
        ld (.both+1),a
        ld l,0
.cell:  ld a,(inner)
        cp (hl)
        jr nz,.edge
.both:  ld (hl),0               ; both colours of the cell the same, so its dots do not matter
        push hl
        ld a,h
        and $83
        ld d,a
        and 3
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,d
        and $80
        or $40
        or e
        ld h,a
        ld a,$FF
        DUP 7
        ld (hl),a
        inc h
        EDUP
        ld (hl),a
        pop hl
.colour: ld (hl),0
        jr .n
.edge:
.colour2: ld (hl),0
.n:     inc l
        jr nz,.cell
        inc h
        ld a,h
        and $7F
        cp $5B
        jr nz,.cell
        ret
