; ONE PORT, prototype. Two still pictures, one on each screen of the Spectrum 128. No instruction of this program writes to them.
; All that moves is the moment at which port $3FFD (the paging port, reached without delay) switches from one screen to the other:
; in each of 184 lines the lit picture begins at one multiple of 16 dots and ends at another. One byte of the film says where.
PAGING  EQU $3FFD
LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
SHIFT   EQU -153                ; so that the first line routine begins at the right cycle

        INCLUDE "wait.asm"
        INCLUDE "data.inc"

        ORG $8000
start:  ld sp,$BE00
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        im 2
        xor a
        out ($FE),a
        ei
first:  xor a
        ld (index),a
        ld (part),a
        ld hl,$C000
next:   ld (place),hl
        ld a,(index)            ; which bank holds this part of the film?
        ld e,a
        ld d,0
        ld hl,banks
        add hl,de
        ld a,(hl)
        or $10
        ld e,a                  ; E: the dark picture, D: the lit one
        or $08
        ld d,a
        ld (screens),de
        ld bc,PAGING
        out (c),e
        exx
        ld de,(place)
        exx
        halt
        WAITLONG LINE0 + 32 - 10 - 78
sync:   ld a,($4000)            ; removes the 0 to 3 cycles by which HALT ends late
        WAITLONG TOP * 228 + SHIFT
        ld de,(screens)
        exx
        ld a,(de)               ; the first line: the same steps as at the end of each line routine
        inc de
        ld l,a
        ld h,high low_
        ld c,(hl)
        inc h
        ld h,(hl)
        ld l,c
        push hl
        exx
        ret
finish: ld hl,(frames)
        inc hl
        ld (frames),hl
        ld a,(count)            ; the next picture of the film
        inc a
        ld (count),a
        cp FRAMES
        jr nz,.more
        xor a
        ld (count),a
        jp first
.more:  exx                     ; DE' is behind the last line
        push de
        exx
        pop hl
        ld a,(part)
        inc a
        ld (part),a
        cp PER
        jp nz,next
        xor a
        ld (part),a
        ld hl,index
        inc (hl)
        ld hl,$C000
        jp next
index:  DB 0
part:   DB 0
count:  DB 0
place:  DW 0
screens: DW 0
banks:  DB 0,1,3,4,6
dbg:    DB "DBG!"
frames: DW 0
        DS 30

        ; A line: 228 cycles. Begins 27 cycles before the line's first pair of cells is read. The writes to the port end at cycle 6 of a
        ; group of 8, where both emulators agree. Behind the picture the routine takes the byte of the next line and jumps to its routine
        MACRO LINEROUTINE n_,a_,b_
routine_n_:
        IF b_ == 0
        WAIT 153
        ELSE
        WAIT 13 + 8 * a_
        out (c),d
        WAIT 8 * (b_ - a_) - 12
        out (c),e
        IF b_ < 16
        WAIT 128 - 8 * b_
        ENDIF
        ENDIF
        exx
        ld a,(de)
        inc de
        ld l,a
        ld h,high low_
        ld c,(hl)
        inc h
        ld h,(hl)
        ld l,c
        push hl
        exx
        ret
here_   = $
        ORG low_ + n_
        DB low routine_n_
        ORG low_ + 256 + n_
        DB high routine_n_
        ORG here_
        ENDM

low_    EQU $8200               ; the addresses of the routines: 256 low bytes, 256 high bytes
        ASSERT $ <= low_
        ORG low_ + 255
        DB low finish
        ORG low_ + 511
        DB high finish
        ORG low_ + 512
        LINEROUTINES
        ASSERT $ <= $BD00

        ORG $BFBF               ; longer than the interrupt signal, 36 cycles, otherwise the CPU comes here twice
        ex (sp),hl              ; 19
        ex (sp),hl
        ei
        ret

        SLOT 3
        PAGE 7
        ORG $C000
        INCBIN "light.scr"
        FILM
