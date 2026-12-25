; The engine for everything that is calculated live. It lies in bank 2, the scenes themselves (live.asm) in bank 4.
; Two buffers of 32 columns x 128 lines take one dot per column and edge: CB where cyan begins and ends, SB (in bank 5) where the object begins and
; ends. The picture is what you get when these dots are added up from top to bottom with XOR. Address in a buffer: column * 128 + line.
; Inside the object a cell has red paper and cyan ink. On the outline black is needed as well, so there a cell is all red or all cyan.
CTOP    EQU 4                   ; first cell row of the 256 x 128 dots on the screen
CUBECOL EQU 8                   ; the cube has 16 columns from here
UPHI    EQU 32                  ; offsets in the page ranges, 32 bytes each; 0: highest line of the upper side
LOLO    EQU 64
LOHI    EQU 96
OLD     EQU 128                 ; 128: first, 160: end row of each column on screen 5; 192, 224 on screen 7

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

scale:  or a                    ; A * C / 256, rounded, + 64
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
        cp (iy+32)
        jr c,.n2
        ld (iy+32),a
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
        MACRO EDGECELL                  ; a cell with a piece of the outline
        ld a,iyh                ; the stripes are only needed for the choice of the colour, lines 3 and 4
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
        ld a,(paper)            ; the colour of the stripe that covers more
        jr nc,.red
        ld a,(ink)
.red:   ld (bc),a
        NEXTROW
        ENDM
        MACRO EDGECELLS                 ; IXL of them
.e:     EDGECELL
        jp nz,.e
        ENDM


bank7:  ld a,7                  ; choose the bank at $C000; the interrupt puts it back
        jr setbank
bank4:  ld a,4
setbank: push bc
        ld (bank),a
        push hl
        ld hl,screen
        or (hl)
        pop hl
        ld bc,PAGING
        out (c),a
        pop bc
        ret

gated:  push hl                 ; the first picture of a scene waits until the film before it stands still
        push de
        push af
.g:     ld hl,(time)
        ld de,(gate)
        or a
        sbc hl,de
        jr c,.g
        pop af
        pop de
        pop hl
        ret

; ---- shapes of any kind: every cell looks at the dots of the outline
filla:  call gated
        ld a,(hidden)
        rlca
        call c,bank7
        ld (.sp+1),sp
        xor a
.col:   ld (column),a
        ld c,a
        ld h,high ranges
        ld l,a
        ld a,(hl)               ; highest line; 255: nothing here. Rounding can put a stripe one line beside the outline
        dec a
        rrca
        rrca
        rrca
        and 31
        ld (.r0+1),a
        ld a,c
        add a,UPHI
        ld l,a
        ld a,(hl)
        inc a
        rrca
        rrca
        rrca
        and 31
        inc a
        cp 17
        jr c,.r16
        ld a,16
.r16:   ld b,a
        ld (.r1+1),a
        ld a,(hidden)
        rlca
        and 1
        rrca
        rrca
        add a,OLD
        add a,c
        ld l,a
        ld (.old+1),hl
        ld d,(hl)
        add a,32
        ld l,a
        ld e,(hl)               ; D to E: the rows of the last picture on this screen
        ld a,(.r0+1)
        cp b
        jp nc,.empty
        ld a,d
.w1:    cp e
        jr nc,.wdone
.r0:    cp 0
        jr nc,.r1
        call wipe
        inc a
        jr .w1
.r1:    ld a,0
        cp d
        jr nc,.w3
        ld a,d
.w3:    cp e
        jr nc,.wdone
        call wipe
        inc a
        jr .w3
.wdone: ld a,(.r0+1)
        ld b,a
.old:   ld hl,0
        ld (hl),b
        ld a,l
        add a,32
        ld l,a
        ld a,(.r1+1)
        ld (hl),a
        sub b
        ld (.rows_+1),a
        ld ixl,a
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
        ld (.cb+2),a
        ld a,l
        ld (.cb+1),a
        ld a,h
        add a,SB >> 8
        ld h,a
        push hl
        call cell
        push hl
        exx
        pop bc
        exx
        pop hl
.cb:    ld sp,0
        xor a
        ld iyh,a
        ld iyl,a
        ; IXL cells: DE screen, HL outline, SP stripes, BC' attribute
.c:     ld a,(hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        jr nz,.edge
        inc l                   ; no dot of the outline: all or nothing
        ld a,iyl
        or a
        jr z,.black
        inc a
        jr nz,.upright          ; an edge that goes straight down through the cell
        ld a,iyh
        DUP 4
        pop bc
        xor c
        ld (de),a
        inc d
        xor b
        ld (de),a
        inc d
        EDUP
        ld iyh,a
        exx
        ld a,(inner)
        ld (bc),a
        NEXTROW
        jp nz,.c
        jp .done
.black: ld a,iyh                ; rounding can put a dot of a stripe here
        DUP 4
        pop bc
        xor c
        xor b
        EDUP
        ld iyh,a
        ld a,d
        add a,8
        ld d,a
        exx
        xor a
        ld (bc),a
        NEXTROW
        jp nz,.c
        jp .done
.upright: dec l
.edge:  ld a,l
        sub 7
        ld l,a
        EDGECELL
        jp nz,.c
.done:  pop hl
        ld hl,0
        push hl
.rows_: ld b,0
        ld a,b
        add a,a
        add a,a
        neg
        add a,low .endp
        ld (.jump+1),a
.jump:  jp .endp
        ALIGN 128
        DUP 64
        push hl
        EDUP
.endp:
.sp:    ld sp,0
.nextc: ld a,(column)
        inc a
        cp 32
        jp nz,.col
        jp bank4
.empty: ld a,d
.e1:    cp e
        jr nc,.e2
        call wipe
        inc a
        jr .e1
.e2:    ld hl,(.old+1)
        ld (hl),16
        ld a,l
        add a,32
        ld l,a
        ld (hl),0
        jr .nextc

; ---- the window of tunnel and hills: a rectangle that grows from the middle. A: its size, 7 and more: everything, C: columns left out at the sides
window: call gated
        ld b,a
        cp 7
        jr c,.w0
        ld b,6
.w0:    push bc
        ld a,b
        cp 6
        call c,blank
        pop bc
        ld a,b
        cp 6
        ld a,16
        jr z,.w1
        ld a,b
        add a,a
        inc a
        inc a
.w1:    sub c
        ld (.half+1),a
        ld a,(hidden)
        rlca
        call c,bank7
        ld a,b                  ; rows 6 - A to 7 + A
        add a,a
        inc a
        inc a
        ld ixl,a
        ld a,6
        sub b
        ld b,a
        ld a,16
.half:  ld d,0
        sub d
        ld c,a
.row:   push bc
        call cell
        ld a,(.half+1)
        ld b,a
        ld a,(inner)
.c:     ld (hl),a
        inc l
        ld (hl),a
        inc l
        djnz .c
        pop bc
        inc b
        dec ixl
        jr nz,.row
        jp bank4

; ---- two colours everywhere: columns D to E - 1, rows B to C - 1 of the 16; no outline, attributes stay
fillf:  call gated
        ld a,(hidden)
        rlca
        call c,bank7
        ld (.sp+1),sp
        ld a,e
        ld (.end+1),a
        ld a,b
        ld (.b+1),a
        add a,a
        ld l,a
        ld h,0
        ld a,d
        push af
        ld de,.table
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (.go+1),de
        pop af
        ld d,a
        ld a,b                  ; bytes to clear: 8 * (14 - B), four pushes per row
        add a,a
        add a,a
        add a,low .push
        ld (.clear+1),a
        ld a,b
        add a,a
        add a,a
        add a,a
        ld (.y+1),a
.col:   ld a,d
        ld (column),a
        ld c,a
.b:     ld b,0
        srl a
        ld h,a
.y:     ld a,0
        jr nc,.even
        or 128
.even:  ld l,a
        ld a,h
        add a,CB >> 8
        ld h,a
        ld (.cb+1),hl
        call cell
        ld h,d                  ; first line of the cell
.cb:    ld sp,0
        xor a
.go:    jp 0
.r0:
        DUP 3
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
        set 5,e
        ld d,h
.r1:
        DUP 3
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
        res 5,e
        set 6,e
        ld d,h
.r2:
        DUP 3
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
        set 5,e
        ld d,h
.r3:
        DUP 3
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
        res 5,e
        res 6,e
        res 7,e
        inc d
        ld h,d
.r4:
        DUP 3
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
        set 5,e
        ld d,h
.r5:
        DUP 3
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
        res 5,e
        set 6,e
        ld d,h
.r6:
        DUP 3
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
        set 5,e
        ld d,h
.r7:
        DUP 3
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
        res 5,e
        res 6,e
        set 7,e
        ld d,h
.r8:
        DUP 3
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
        set 5,e
        ld d,h
.r9:
        DUP 3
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
        res 5,e
        set 6,e
        ld d,h
.r10:
        DUP 3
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
        set 5,e
        ld d,h
.r11:
        DUP 3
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
        res 5,e
        res 6,e
        res 7,e
        inc d
        ld h,d
.r12:
        DUP 3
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
        set 5,e
        ld d,h
.r13:
        DUP 3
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
        pop hl                  ; the line behind the last row may have dots, too
        ld hl,0
        push hl
.clear: jp .push
        ALIGN 64
.push:
        DUP 56
        push hl
        EDUP
.sp:    ld sp,0
        ld a,(column)
        inc a
        ld d,a
.end:   cp 0
        jp nz,.col
        jp bank4
.table: DW .r0,.r1,.r2,.r3,.r4,.r5,.r6,.r7,.r8,.r9,.r10,.r11,.r12,.r13

; ---- from the buffers to the hidden screen, column by column
fillc:  call gated
        ld a,(hidden)
        rlca
        call c,bank7
        ld (.sp+1),sp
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
        ld a,(col0)
.col:   ld (column),a
        ld c,a
        ld h,high ranges
        ld a,(hidden)           ; the rows that this screen showed last time
        rlca
        and 1
        rrca
        rrca                    ; 64 for screen 7
        add a,OLD
        add a,c
        ld l,a
        ld (.old+1),hl
        ld d,(hl)
        add a,32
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
        add a,32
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
        add a,(SB - CB) >> 8 & 255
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
        ld a,(inner)
        ld c,a
        exx
        ld (hl),0               ; the last dot of the upper side may lie on the first line here
        ld a,iyh
.i:
        DUP 3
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
        ld (hl),c               ; red paper, cyan ink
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
        ld a,b
        add a,a
        add a,a
        neg
        add a,low .endp
        ld (.jump+1),a
.jump:  jp .endp
        ALIGN 128
        DUP 64
        push hl
        EDUP
.endp:
.sp:    ld sp,0
.nextc: ld a,(column)
        inc a
        ld hl,col1
        cp (hl)
        jp nz,.col
        jp bank4
.empty: ld a,d
.e1:    cp e
        jr nc,.old
        call wipe
        inc a
        jr .e1
.old:   ld hl,0
        ld (hl),16
        ld a,l
        add a,32
        ld l,a
        ld (hl),0
        jr .nextc

; the cell of row B, column C (C + CLEFT on the screen): DE bitmap, HL attribute; keeps B, C
cell:   ld a,b
        add a,CTOP
.any:   ld e,a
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


column: DB 0
hidden: DB $40                  ; $40: screen 5, $C0: screen 7
paper:  DB 2                    ; must lie in this order
ink:    DB 5
bank:   DB 4
screen: DB $10                  ; with bit 3 if screen 7 is shown
left:   DB 0
right:  DB 0
side:   DB 0
odd:    DB 0
col0:   DB CUBECOL              ; columns of the fill routine for shapes without dents
col1:   DB CUBECOL + 16
