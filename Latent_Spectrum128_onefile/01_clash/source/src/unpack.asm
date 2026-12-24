; Turns a packed picture into a list for the stack. The format is described in gen/pack.py: single bits, half bytes and bytes in one stream.
; HL source, DE list, C the bits (shifted out at the top, a 1 follows them), B the present byte of the edge, IY its place in the circle

        MACRO GETBIT            ; the next bit goes to the carry flag
        sla c
        jr nz,1F
        ld c,(hl)
        inc hl
        rl c
1:
        ENDM

unpack: ld a,(hl)               ; the flags
        inc hl
        ld (flags),a
        and 3
        ld (de),a
        inc de
        ld c,$80
        xor a
        ld (half),a
        ld a,(flags)
        bit 2,a
        ld a,$40
        call nz,runs
        ld a,(flags)
        bit 3,a
        ld a,$C0
        call nz,runs
        ld a,(flags)
        bit 4,a
        call nz,colours
        ld a,(flags)
        bit 5,a
        call nz,rows
        ld a,(flags)
        rra
        jr c,.fill
        ld a,low drawn          ; one screen: nothing has to be exact
        ld (de),a
        inc de
        ld a,high drawn
        ld (de),a
        inc de
        ret
.fill:  ld a,low pause          ; two screens: pauses until WINDOW
        ld (de),a
        inc de
        ld a,high pause
        ld (de),a
        inc de
        ld a,(hl)
        inc hl
        ld (de),a
        inc de
        ld a,(hl)
        inc hl
        ld b,a
        and 3
        ld (de),a
        inc de
        push hl
        ld a,b                  ; the number of the small pauses, times 10
        and $FC
        rrca                    ; 2n
        ld c,a
        add a,a
        add a,a                 ; 8n
        add a,c
        ld c,a
        ld b,0
        ld hl,pauses
        add hl,bc
        ld bc,10
        ldir
        pop hl
        ret

runs:   ld (.base+1),a
        ld a,(hl)
        inc hl
        ld ixl,a
        ld iyl,0
        ld b,0
.run:   GETBIT
        jr nc,.same
        GETBIT
        jr c,.far
        exx
        inc c                   ; the next column
        exx
        jr .same
.far:   ld a,(hl)
        inc hl
        exx
        ld c,a
        exx
.same:  ld a,(hl)               ; the first line
        inc hl
        exx
        ld b,a
        exx
        ld a,1                  ; how many lines
.len:   GETBIT
        jr nc,.got
        GETBIT
        adc a,a
        jr .len
.got:   exx                     ; alternative registers: B line, C column, D lines left, E lines in this cell, HL address
        ld d,a
        ld a,b
        and $38
        add a,a
        add a,a
        or c
        ld l,a
        ld a,b
        and 7
        ld e,a
        ld a,b
        rrca
        rrca
        rrca
        and $18
        or e
.base:  or $40
        ld h,a
        ld a,8
        sub e
.cell:  cp d
        jr c,.part
        ld a,d
.part:  ld e,a
        ld a,d
        sub e
        ld d,a
        ld a,e
        dec a
        rrca
        rrca
        rrca
        exx
        ld (de),a
        inc de
        ld a,high down1
        ld (de),a
        inc de
        exx
        ld a,l
        exx
        ld (de),a
        inc de
        exx
        ld a,h
        exx
        ld (de),a
        inc de
        exx
        ld a,l                  ; the next cell below, its first line
        add a,32
        ld l,a
        ld a,h
        jr nc,.third
        add a,8
.third: and $F8
        ld h,a
        ld a,e
        exx
        ld ixh,a
.value: GETBIT
        jr c,.moves
.put:   ld a,b
        ld (de),a
        inc de
        dec ixh
        jr nz,.value
.next:  bit 0,e                 ; an odd number of values
        jr z,.even
        inc de
.even:  exx
        inc d
        dec d
        ld a,8
        jr nz,.cell
        exx
        dec ixl
        jp nz,.run
        ret
.moves: GETBIT
        jr c,.back
        inc iyl
        ld b,(iy+0)
        jr .put
.back:  GETBIT
        jr c,.other
        dec iyl
        ld b,(iy+0)
        jr .put
.other: call nibble
        ld b,a
        ld a,iyl
        and 15
        cp b
        jr z,.raw
        ld iyl,b
        ld b,(iy+0)
        jr .put
.raw:   ld a,(hl)               ; none of the 16 patterns
        inc hl
        ld (de),a
        inc de
        ld b,(iy+0)
        dec ixh
        jr nz,.value
        jr .next

nibble: ld a,(half)
        or a
        jr z,.new
        ld b,a
        xor a
        ld (half),a
        ld a,b
        and 15
        ret
.new:   ld a,(hl)
        and 15
        or $80
        ld (half),a
        ld a,(hl)
        inc hl
        rrca
        rrca
        rrca
        rrca
        and 15
        ret

colours: ld b,(hl)              ; groups of equal attributes
        inc hl
.group: push bc
        ld a,(hl)
        inc hl
        ld (.low+1),a
        ld a,(hl)
        inc hl
        push af
        and $80                 ; the screen: $58 or $D8
        ld b,a
        pop af
        push af
        rrca
        rrca
        rrca
        and 3
        or b
        or $58
        ld (.high+1),a
        pop af
        and 7
        add a,low inks
        ld (.ink+1),a
.ink:   ld a,(inks)
        ld (.value+1),a
        pop bc
        push bc
        ld a,1
.len:   GETBIT
        jr nc,.got
        GETBIT
        adc a,a
        jr .len
.got:   ld (bits),bc
        ld b,a
.one:   ld a,low side1
        ld (de),a
        inc de
        ld a,high side1
        ld (de),a
        inc de
.low:   ld a,0
        ld (de),a
        inc de
        inc a
        ld (.low+1),a
.high:  ld a,0
        ld (de),a
        inc de
.value: ld a,0
        ld (de),a
        inc de
        inc de
        djnz .one
        pop bc
        ld a,(bits)
        ld c,a
        djnz .group
        ret

rows:   ld b,(hl)               ; lines that get another routine
        inc hl
.group: push bc
        ld b,(hl)               ; first line
        inc hl
        ld a,(hl)               ; routine: 64 bytes each
        inc hl
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,high LINE1
        add a,h
        ld h,a
        ld (.what+1),hl
        ld l,b
        ld h,0
        add hl,hl
        ld bc,TABLE
        add hl,bc
        ld (.where+1),hl
        pop hl
        pop bc
        push bc
        ld a,1
.len:   GETBIT
        jr nc,.got
        GETBIT
        adc a,a
        jr .len
.got:   ld (bits),bc
        push hl
        ld b,a
.where: ld hl,0
.pair:  ld a,b
        cp 2
        ld a,low line2
        jr nc,.two
        ld a,low line1
.two:   ld (de),a
        inc de
        ld a,high line1
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        push hl
.what:  ld hl,0
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        pop hl
        ld a,4
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        dec b
        jr z,.end
        djnz .pair
.end:   pop hl
        pop bc
        ld a,(bits)
        ld c,a
        djnz .group
        ret

flags:  DB 0
half:   DB 0
bits:   DW 0
inks:   DB $42,$45,$55,$47,$01
        ASSERT high inks == high (inks + 4)
