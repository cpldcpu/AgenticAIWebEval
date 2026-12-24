; Latent Spectrum 128 toolchain smoke test (not a production).
; A chart of the 15 colours, a stable raster with two switches between the screens and one border colour on each of 64 lines,
; a 440 Hz tone, and a debug block. The switches lie in the safe half of the video chip's rhythm, see tools/readme.md.
; Nothing from the ROM is used.
; Build: node tools/build.mjs 00_smoke          -DNOHALT: the interrupt meets instructions instead of HALT, the raster has to shake
;                                               -DEDGES: the first switch comes one cycle later on every line. The emulators disagree here
;                                               -DBIG: rubbish in all banks, to test the loader

LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
FIRST   EQU 64                  ; first line of the raster, counted from the top of the picture
LINES   EQU 64
PAGING  EQU $3FFD               ; reaches the paging port like $7FFD, but the video chip never delays it: A14 is 0

        INCLUDE "wait.asm"

        ORG $8000
start:  ld hl,$4000             ; both screens empty
        call clear
        ld a,$17
        call setpage
        ld hl,$C000
        call clear
        ld hl,$5800             ; the chart: eight colours, four cells each, and the same with BRIGHT
        ld c,0
.row:   ld b,32
.cell:  ld a,32
        sub b
        and $1C
        add a,a
        or c
        ld (hl),a
        inc hl
        djnz .cell
        ld a,h
        ld c,0
        ld a,l
        and $40
        jr z,.dark
        ld c,$40
.dark:  ld a,l
        and $80
        jr z,.row
        ld hl,$5800 + 8 * 32    ; the split: red in one screen, cyan in the other
        ld a,2 * 8
        call band
        ld hl,$D800 + 8 * 32
        ld a,5 * 8
        call band
        ld hl,tone              ; the music: one note
        ld e,0
.reg:   ld bc,$FFFD
        out (c),e
        ld b,$BF
        ld a,(hl)
        out (c),a
        inc hl
        inc e
        ld a,e
        cp 14
        jr nz,.reg
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        im 2
        ei
main:   ld a,(frames)           ; a loop whose length changes every frame, made of instructions with odd lengths
        and 15
        inc a
        ld b,a
.w:     ld a,(ix+0)
        ld a,r
        djnz .w
        IFNDEF NOHALT
        halt
        ENDIF
        jr main

clear:  ld d,h
        ld e,l
        inc de
        ld bc,6911
        ld (hl),0
        ldir
        ret
band:   ld b,0
.b:     ld (hl),a
        inc hl
        djnz .b
        ret
setpage: ld bc,PAGING
        out (c),a
        ret
tone:   DB 252,0, 0,0, 0,0, 0, $3E, 15,0,0, 0,0, 0       ; 1773450 / 16 / 252 = 439.8 Hz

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
        WAITLONG LINE0 + 32 - 119 - 14  ; 119 cycles since the interrupt, 14 from the end of this wait to the read
        ld hl,$4000
        ld a,(hl)               ; the read begins 0 to 3 cycles after the start of a group of 8, depending on the phase of HALT, and
                                ; the video chip holds it until cycle 6 of the group. From here on every frame runs on the same cycle
        WAITLONG FIRST * 228 - 60
        ld bc,PAGING
        ld de,$1810             ; D: screen in bank 7, E: screen in bank 5
line_   = 0
        DUP LINES
        IFDEF EDGES
        WAIT 24 + line_ % 32    ; one cycle later on each line
        out (c),d               ; 12
        WAIT 72 - line_ % 32
        ELSE
        WAIT 27 + line_ / 8 * 8 % 32
        out (c),d               ; 12, one step of 16 dots every eight lines
        WAIT 69 - line_ / 8 * 8 % 32
        ENDIF
        out (c),e               ; 12
        WAIT 52
        ld a,line_ % 8          ; 7
        out ($FE),a             ; 11, while the beam goes back: one colour per line
        WAIT 228 - 96 - 12 - 12 - 52 - 18
line_   = line_ + 1
        EDUP
        xor a
        out ($FE),a
        ld hl,(frames)
        inc hl
        ld (frames),hl
        xor a
        ld (busy),a
irqout: pop hl
        pop de
        pop bc
        pop af
        ei
        ret

dbg:    DB "DBG!"
frames: DW 0
overrun: DW 0
endline: DW 0
        DS 26
busy:   DB 0
        ASSERT $ <= $BE00

        ORG $BFBF
        jp irq

        IFDEF BIG
seed    = 1
        MACRO NOISE n
        DUP n
seed    = (seed * 1103515245 + 12345) & $7FFFFFFF
        DB (seed >> 16) & 255
        EDUP
        ENDM
        SLOT 3
        PAGE 0
        ORG $C000
        NOISE 16384             ; does not get smaller: loaded raw
        PAGE 1
        ORG $C000
        NOISE 8000
        PAGE 3
        ORG $D000
        NOISE 9000
        PAGE 4
        ORG $FFF0
        NOISE 16
        PAGE 6
        ORG $C000
        NOISE 100
        PAGE 7
        ORG $DB00
        NOISE 9472
        ORG $6000
        NOISE 8176
        ENDIF
