; CLASH, a demo for the original ZX Spectrum 128 by Latent. Two figures, red and cyan, on black. A cell of 8 x 8 dots holds two colours.
; First everything is on one screen, and where the figures touch, one takes the colour of the other. Later both screens are used:
; each line starts on one of them and changes up to two times to the other, so that both figures keep their colours.
;
; Interrupt, every frame:  the list (a picture, or only pauses: always WINDOW cycles) - synchronise - 153 lines - music - choose the next list
;                          with one screen: the list - music - choose the next list
; Main loop:               unpacks pictures ahead into two ring buffers, 6 KB and later 14 KB: up to 31 pictures
; Bank 5: $6000 the first pictures, then the second buffer. Bank 2: $8000 the first buffer, $9800 routines of the lists, $9900 the circle of edges, $9A00 program, $A000 line routines, $A800 table of lines, then unpacker and music
PAGING  EQU $3FFD               ; reaches the paging port like $7FFD, but the video chip never delays it: A14 is 0
LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
SHIFT   EQU -121                ; so that the first line routine begins at the right cycle
BUFFER1 EQU $8000
END1    EQU $9800
BUFFER2 EQU $6000               ; free when the first pictures have been unpacked
END2    EQU $7FF0
ROOM    EQU BIGGEST + 4         ; the longest list
QUEUE   EQU 31
CIRCLE  EQU $9900
LINE1   EQU $A000
STACK   EQU $BE00

        INCLUDE "wait.asm"
        INCLUDE "data.inc"

        ORG $9A00
start:  ld sp,STACK
        ld hl,$4000             ; both screens empty: black and red
        call clear
        ld bc,PAGING
        ld a,$17
        out (c),a
        ld hl,$C000
        call clear
        ld hl,TABLE
        ld b,LINES
.t:     ld (hl),low (LINE1 + PLAIN * 64)
        inc hl
        ld (hl),high (LINE1 + PLAIN * 64)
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
        ld iy,CIRCLE
        call music_init
        ld bc,PAGING
        ld a,$10
        out (c),a
        ei

main:   ld a,(full)
        cp QUEUE
        jr nc,main
        or a
        jr z,.free              ; nothing is waiting: there is room
        ld hl,(oldest)          ; the oldest list that is still needed lies ahead. Is it far enough?
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(write)
        ex de,hl
        or a
        sbc hl,de
        jr c,.free
        ld bc,ROOM
        sbc hl,bc
        jr c,main
.free:  ld hl,(source)
.next:  ld a,(hl)               ; how many frames, or 0 and an order
        inc hl
        or a
        jr z,.order
        ld de,(write)
        push de
        ld (de),a
        inc de
        call unpack
        ld (source),hl
        ld h,d                  ; the end of the list, an even address
        ld l,e
        ld bc,ROOM              ; does the next one fit behind it?
        ld a,(write+1)
        cp high BUFFER1
        jr c,.second
        add hl,bc
        ld bc,END1
        or a
        sbc hl,bc
        jr c,.fits
        ld de,BUFFER1
        ld a,(wide)
        or a
        jr z,.fits
        ld de,BUFFER2
        jr .fits
.second: add hl,bc
        ld bc,END2
        or a
        sbc hl,bc
        jr c,.fits
        ld de,BUFFER1
.fits:  ld (write),de
        pop de
        ld hl,(newest)          ; into the queue
        ld (hl),e
        inc hl
        ld (hl),d
        ld hl,newest
        call advance
        ld hl,full
        inc (hl)
        jr main
.order: ld a,(hl)
        inc hl
        or a
        jr z,.piece
        dec a
        jr z,.call
        dec a
        jr z,.back
        xor a
        ld (ended),a            ; the end: the last picture stays
        jr $
.piece: ld a,1                  ; go on in the next piece of memory. The first one is free now
        ld (wide),a
        ld a,(piece)
        inc a
        call page
        ld hl,(where)
        jr .next
.call:  ld a,(piece)            ; pictures that are shown twice
        ld (called),a
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (caller),hl
        push de
        call page
        pop hl
        jp .next
.back:  ld a,(called)
        call page
        ld hl,(caller)
        jp .next

page:   ld (piece),a            ; A: number of the piece
        ld l,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld de,pieces
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (where),de
        di                      ; the interrupt may change the screen
        ld (bank),a
        ld hl,now
        or (hl)
        ld bc,PAGING
        out (c),a
        ei
        ret

advance: ld a,(hl)              ; a pointer into the queue moves to the next place; the queue begins at a multiple of 64
        add a,2
        and 63
        or low queue
        ld (hl),a
        ret

clear:  ld d,h
        ld e,l
        inc de
        ld (hl),0
        ld bc,6144
        ldir
        ld (hl),$42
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
        ld a,(first)            ; 13
        out (c),a               ; 12
        ld sp,(list)            ; 20
        ret                     ; 10: WINDOW cycles until `shown`, or any number until `drawn`
shown:  WAITLONG LINE0 + 32 - 10 - 119 - 85 - WINDOW
        ; The interrupt comes up to 20 cycles late, because the main loop does not wait in HALT. Reads from slow memory remove this.
        ; In cycles 0 to 127 of a line the video chip holds a read until cycle 6 of a group of 8. After this read the time is right, or 8, 16 or
        ; 24 cycles too late. Then a read at the end of a line: at cycle 121 it is held until 126, 8 cycles later, at 129, it is not held.
        ; 8 cycles become 3, and the next read in the picture removes them. Each round takes away 8 cycles
        ld a,($4000)
        DUP 3
        WAITLONG 121 + 228 - 41 - 10
        ld a,($4000)
        WAITLONG 33 + 228 - 129 - 10
        ld a,($4000)
        EDUP
        WAITLONG (TOP - 6) * 228 + SHIFT
        ld bc,PAGING
        ld de,$1F17             ; D: screen in bank 7, E: screen in bank 5; bank 7 at $C000 in both
        ld sp,TABLE
        ret
after:  out (c),e               ; below the raster: the first screen, with the captions
drawn:  ld sp,(save)
        ld a,(running)          ; the music starts with the first picture
        or a
        call nz,music
        ld hl,(frames)
        inc hl
        ld (frames),hl
        ld a,(shows)            ; did the list of this frame come from a buffer? then the buffer is free again
        or a
        jr z,.same
        ld hl,oldest
        call advance
        ld hl,full
        dec (hl)
        ld hl,(pictures)
        inc hl
        ld (pictures),hl
        xor a
        ld (shows),a
        ld hl,idle1             ; until the next picture: a list without changes
        ld a,(raster)
        or a
        jr z,.list
        ld hl,idle2
.list:  ld (list),hl
.same:  ld hl,stay              ; is the next frame the time for a new picture?
        dec (hl)
        jr nz,.done
        inc (hl)
        ld a,(full)
        or a
        jr nz,.new
        ld a,(ended)
        or a
        jr z,.done
        ld hl,(late)            ; not ready: later pictures are shorter, so that the music does not run away
        inc hl
        ld (late),hl
        ld hl,debt
        inc (hl)
        jr .done
.new:   ld (shows),a
        ld (running),a
        ld de,(oldest)
        ld a,(de)
        ld c,a
        inc de
        ld a,(de)
        ld d,a
        ld e,c
        ld a,(de)
        ld b,a
        ld a,(debt)
        or a
        jr z,.time
        dec b
        jr z,.short
        dec a
        ld (debt),a
        jr .time
.short: inc b
.time:  ld (hl),b
        inc de
        ld a,(de)               ; bit 0: two screens, bit 1: which one is seen otherwise
        inc de
        ld (list),de
        ld b,a
        and 1
        ld (raster),a
        ld a,b
        and 2
        add a,a
        add a,a
        or $10
        ld (screen),a
        or 7
        ld (first),a
.done:  ld a,(shows)            ; the screen of this frame stays until the next one begins
        or a
        jr nz,.keep
        ld a,(screen)
        ld (now),a
.keep:  ld a,(now)
        ld hl,bank
        or (hl)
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

list:   DW idle1
oldest: DW queue
newest: DW queue
write:  DW BUFFER1
source: DW FIRSTPIC
wide:   DB 0
ended:  DB 1
where:  DW 0
caller: DW 0
save:   DW 0
piece:  DB 0
called: DB 0
bank:   DB 0
screen: DB $10
now:    DB $10
first:  DB $17
raster: DB 0
full:   DB 0
shows:  DB 0
running: DB 0
debt:   DB 0
stay:   DB 25                   ; wait until the buffers are full
busy:   DB 0
pieces: PIECES
idle1:  DW drawn
idle2:  IDLE
pauses: PAUSES

dbg:    DB "DBG!"
frames: DW 0
overrun: DW 0
endline: DW 0
late:   DW 0
pictures: DW 0
        DS 22

side1:  pop hl                  ; an attribute
        pop de
        ld (hl),e
        ret
line1:  pop hl                  ; an entry of the table of lines: 50 cycles
        pop de
        ld (hl),e
        inc hl
        ld (hl),d
        ret
line2:  pop hl                  ; two equal ones: 76
        pop de
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        ret
        ASSERT high line1 == high line2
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
        ALIGN 64
queue:  DS 64
        ASSERT $ <= LINE1

        ; the routines of the lists. RET takes the next one from the list
        ORG $9800
down1:                          ; n lines of a cell: 20 + 16n - 4 cycles, or 20 + 16n + 1 if n is odd
n_      = 1
        DUP 8
        ORG down1 + (n_ - 1) * 32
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

        ORG CIRCLE              ; an edge that moves by one dot: the next or the previous pattern
        DUP 16
        DB 0,1,3,7,15,31,63,127,255,254,252,248,240,224,192,128
        EDUP

        ; a line: 228 cycles with its RET, begins 42 cycles before the line's first pair of cells is read. The writes to the port end at
        ; cycle 6 of a group of 8, where both emulators agree. first_ = 1: begins with the screen in bank 7. a_, b_: the pairs where it changes
        MACRO ROUTINE i_,first_,a_,b_
        ORG LINE1 + i_ * 64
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
        ASSERT $ <= LINE1 + i_ * 64 + 64
        ENDM
        ROUTINES
        ASSERT $ <= TABLE

        ORG TABLE + LINES * 2 + 2
        INCLUDE "unpack.asm"
        INCLUDE "music.asm"
        ASSERT $ <= STACK - 64

        ORG $BFBF
        jp irq

        PICTURES
