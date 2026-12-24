; CLASH, prototype of the embrace. Two figures, red and cyan, on black. The Spectrum allows two colours per cell of 8 x 8 dots.
; First everything is on one screen, and where the figures touch, one takes the colour of the other. Then the second screen is used too:
; each line starts on one of the screens and changes up to two times to the other, so that both figures keep their colours.
;
; Interrupt, every frame:  the list (a picture, or only pauses: always WINDOW cycles) - synchronise - 160 lines - choose the next list
; Main loop:               unpacks pictures into four buffers
; Bank 2: $8000 four buffers, $9600 program, $9800 routines of the lists and the unpacker, $9C00 one page per line routine, $B000 table of lines
PAGING  EQU $3FFD               ; reaches the paging port like $7FFD, but the video chip never delays it: A14 is 0
LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
SHIFT   EQU -121                ; so that the first line routine begins at the right cycle
BUFSIZE EQU 1408
BUFCOUNT EQU 4
BUFFERS EQU $8000
STACK   EQU $BE00

        INCLUDE "wait.asm"
        INCLUDE "data.inc"

        ORG $9600
start:  ld sp,STACK
        ld hl,$4000             ; both screens empty: black and red in the first, black and cyan in the second
        ld a,$42
        call clear
        ld bc,PAGING
        ld a,$17
        out (c),a
        ld hl,$C000
        ld a,$45
        call clear
        ld hl,TABLE
        ld b,LINES
.t:     ld (hl),0
        inc hl
        ld (hl),PAGE0 + PLAIN
        inc hl
        djnz .t
        ld (hl),low after
        inc hl
        ld (hl),high after
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        im 2
        ld bc,PAGING
        ld a,$10
        out (c),a
        ld hl,$C000
        ld (source),hl
        ei

main:   ld a,(full)             ; a free buffer?
        cp BUFCOUNT
        jr nc,main
        ld hl,(source)
.next:  ld a,(hl)
        inc hl
        or a
        jr z,.bank
        cp 255
        jr z,.again
        ld de,(write)
        ld (de),a               ; the first word of a buffer: how long
        inc de
        inc de
        ld a,(hl)               ; calls for the first screen
        inc hl
        ld ixh,high copy4
        ld iyl,a
        or a
        call nz,items4
        ld a,(hl)
        inc hl
        ld ixh,high copyc
        ld iyl,a
        or a
        call nz,itemsc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ldir
        ld (source),hl
        ld hl,write
        call advance
        ld hl,full
        inc (hl)
        jr main
.bank:  ld hl,(bank)            ; the next bank
        inc hl
        ld (bank),hl
        ld a,(hl)
        ld hl,$C000
        cp $17
        jr nz,.page
        ld hl,$DB00
.page:  ld (curpage),a
        ld bc,PAGING
        out (c),a
        jr .next
.again: ld hl,banks + AGAINBANK
        ld (bank),hl
        ld a,(hl)
        ld hl,again
        jr .page

advance: ld e,(hl)              ; a pointer to a buffer moves to the next one
        inc hl
        ld d,(hl)
        ex de,hl
        ld bc,BUFSIZE
        add hl,bc
        ld a,h
        cp high (BUFFERS + BUFCOUNT * BUFSIZE)
        jr c,.ok
        ld hl,BUFFERS
.ok:    ex de,hl
        ld (hl),d
        dec hl
        ld (hl),e
        ret

        MACRO ITEM base         ; one call: routine, address; then jump to the copying of its values
        ld a,(hl)               ; number of lines - 1, third of the screen, line of the cell
        inc hl
        ld c,a
        and $E0
        ld (de),a
        inc de
        ld a,high down1
        ld (de),a
        inc de
        ld a,(hl)               ; low byte of the address
        inc hl
        ld (de),a
        inc de
        ld a,c
        and $1F
        or base
        ld (de),a
        inc de
        ld a,c
        and $E0
        ld ixl,a
        jp (ix)
        ENDM
items4: ITEM $40
itemsc: ITEM $C0

clear:  ld d,h
        ld e,l
        inc de
        ld (hl),0
        ld bc,6144
        ldir
        ld (hl),a
        ld bc,767
        ldir
        ret

irq:    push af
        push bc
        push de
        push hl
        ld a,(busy)             ; the last frame's work is not finished?
        or a
        jr z,irqok
        ld hl,overrun
        inc (hl)
        jp irqout
irqok:  inc a
        ld (busy),a
        ld (save),sp            ; 20
        ld bc,PAGING            ; 10
        ld a,$17                ; 7
        out (c),a               ; 12
        ld sp,(list)            ; 20
        ret                     ; 10: WINDOW cycles until `shown`
shown:  WAITLONG LINE0 + 32 - 10 - 119 - 79 - WINDOW
        ; The interrupt comes up to 20 cycles late, because the main loop does not wait in HALT. Reads from slow memory remove this.
        ; In cycles 0 to 127 of a line the video chip holds a read until cycle 6 of a group of 8. After this read the time is right, or 8, 16 or
        ; 24 cycles too late. Then a read at the end of a line: at cycle 121 it is held until 126, 8 cycles later, at 129, it is not held.
        ; 8 cycles become 3, and the next read in the picture removes them. Each round takes away 8 cycles
        ld a,($4000)
        DUP 4
        WAITLONG 121 + 228 - 41 - 10
        ld a,($4000)
        WAITLONG 33 + 228 - 129 - 10
        ld a,($4000)
        EDUP
        WAITLONG (TOP - 8) * 228 + SHIFT
        ld bc,PAGING
        ld de,$1F17             ; D: screen in bank 7, E: screen in bank 5; bank 7 at $C000 in both
        ld sp,TABLE
        ret
after:  ld sp,(save)
        ld hl,(frames)
        inc hl
        ld (frames),hl
        ld a,(shows)            ; did the list of this frame come from a buffer? then the buffer is free again
        or a
        jr z,.idle
        ld hl,read
        call advance
        ld hl,full
        dec (hl)
        ld hl,(pictures)
        inc hl
        ld (pictures),hl
.idle:  ld hl,idle
        ld (list),hl
        xor a
        ld (shows),a
        ld hl,stay              ; is the next frame the time for a new picture?
        dec (hl)
        jr nz,.done
        inc (hl)
        ld a,(full)
        or a
        jr nz,.new
        ld hl,(late)
        inc hl
        ld (late),hl
        jr .done
.new:   ld (shows),a
        ld de,(read)
        ld a,(de)
        ld (hl),a
        inc de
        inc de
        ld (list),de
.done:  ld a,(curpage)
        ld bc,PAGING
        out (c),a
        xor a
        ld (busy),a
irqout: pop hl
        pop de
        pop bc
        pop af
        ei
        ret

list:   DW idle
read:   DW BUFFERS
write:  DW BUFFERS
source: DW 0
save:   DW 0
bank:   DW banks
banks:  DB $10,$11,$13,$14,$16,$17
curpage:   DB $10
full:   DB 0
shows:  DB 0
stay:   DB 60                   ; wait until the buffers are full
busy:   DB 0
idle:   IDLE

dbg:    DB "DBG!"
frames: DW 0
overrun: DW 0
endline: DW 0
late:   DW 0
pictures: DW 0
        DS 22
        ASSERT $ <= $9900

        ; the routines of the lists. RET takes the next one from the list
        ORG $9900
down1:                          ; n lines of a cell: 20 + 16n - 4 cycles, or 20 + 16n + 1 if n is odd
n_      = 1
        DUP 8
        ORG $9900 + (n_ - 1) * 32
        pop hl
        DUP n_ / 2
        pop de
        ld (hl),e
        inc h
        ld (hl),d
        inc h
        EDUP
        IF n_ % 2
        pop de
        ld (hl),e
        ELSE
        ORG $ - 1               ; the last step is not needed
        ENDIF
        ret
n_      = n_ + 1
        EDUP
        MACRO COPY list_
        DUP 8
        ORG list_ + (n_ - 1) * 32
        DUP n_
        ldi
        EDUP
        IF n_ % 2
        inc de
        ENDIF
        dec iyl
        IF list_ == copy4
        jp nz,items4
        ELSE
        jp nz,itemsc
        ENDIF
        ret
n_      = n_ + 1
        EDUP
        ENDM
copy4   EQU $9A00
copyc   EQU $9B00
n_      = 1
        COPY copy4
n_      = 1
        COPY copyc
        ORG $9B18               ; between the routines of copyc is room, but keep the small ones together
        ORG $B200
side1:                          ; one or two attributes
line1:  pop hl
        pop de
        ld (hl),e
        ret
side2:  pop hl
        pop de
        ld (hl),e
        inc l
        ld (hl),d
        ret
line2:  pop hl                  ; two entries of the table of lines
        pop de
        ld (hl),e
        inc hl
        inc hl
        ld (hl),d
        ret
pause:  pop bc                  ; 15 + 26n
.p:     dec bc
        ld a,b
        or c
        jr nz,.p
        ret
pause10: ret
pause14: nop
        ret
pause16: inc hl
        ret
pause17: ld a,0
        ret

        ; a line: 228 cycles with its RET, begins 42 cycles before the line's first pair of cells is read. The writes to the port end at
        ; cycle 6 of a group of 8, where both emulators agree. first_ = 1: begins with the screen in bank 7. a_, b_: the pairs where it changes
        MACRO ROUTINE i_,first_,a_,b_
        ORG (PAGE0 + i_) * 256
        IF first_
        out (c),d
        ELSE
        out (c),e
        ENDIF
        IF a_ == 16
        WAIT 206
        ELSE
        WAIT 8 * a_ + 16
        IF first_
        out (c),e
        ELSE
        out (c),d
        ENDIF
        IF b_ == 16
        WAIT 178 - 8 * a_
        ELSE
        WAIT 8 * (b_ - a_) - 12
        IF first_
        out (c),d
        ELSE
        out (c),e
        ENDIF
        WAIT 178 - 8 * b_
        ENDIF
        ENDIF
        ret
        ENDM
        ROUTINES
        ASSERT $ <= TABLE

        ORG $BFBF
        jp irq

        PICTURES
