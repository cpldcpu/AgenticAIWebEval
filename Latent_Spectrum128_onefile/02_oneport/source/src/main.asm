; ONE PORT, a demo for the original ZX Spectrum 128 by Latent. Two still pictures, one on each screen: a coast by night with a ship, and the same
; coast in the light with its wreck. No instruction of this program writes to them. All that moves is the moment at which port $7FFD switches from
; one screen to the other. It is reached as $3FFD, because then the video chip never delays it.
;
; Interrupt, every frame: wait - synchronise - 184 lines - music - the next picture of the film - texts
; Main loop:              unpacks films into three banks, a few seconds before they are needed; twice it adds up all bytes of both screens
; Bank 2: $8000 program, $8500 addresses of the line routines, $8700 line routines, then music. Bank 5: $6000 one packed film, $7B40 lists. Banks 3, 4, 6: films, 0, 1, 7: packed films
PAGING  EQU $3FFD
LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
SHIFT   EQU -171                ; so that the first line routine begins at the right cycle
STAGE   EQU $6000               ; a packed film is copied here first: it and its target cannot both be at $C000
STACK   EQU $BE00
routines EQU $8500              ; 256 low bytes, 256 high bytes

        INCLUDE "wait.asm"
        INCLUDE "data.inc"

        ORG $8000
start:  ld sp,STACK
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        im 2
        ld hl,band              ; no text yet
        ld b,33
.b:     ld (hl),0
        inc hl
        djnz .b
        ld (hl),255
        call music_init
        call segment
        ei

        ld ix,jobs
main:   ld e,(ix+0)             ; wait for the frame of the next job
        ld d,(ix+1)
        ld a,d
        inc a
        jr z,$                  ; nothing left to do
.wait:  ld hl,(time)
        or a
        sbc hl,de
        jr c,.wait
        ld a,(ix+2)
        or a
        jr nz,sum
        ld a,(ix+4)             ; copy the packed film
        call page
        ld l,(ix+5)
        ld h,(ix+6)
        ld c,(ix+7)
        ld b,(ix+8)
        ld de,STAGE
        ldir
        ld a,(ix+3)             ; unpack it
        call page
        ld hl,STAGE
        ld de,$C000
        call dzx0_turbo
        ld hl,(time)
        ld (done),hl
        ld de,9
        add ix,de
        jr main

sum:    ld a,7                  ; add up all bytes of both screens
        call page
        ld de,$4000
        ld hl,0
        call .add
        ld de,$C000
        call .add
        ld (checksum),hl
        ld de,SUM
        or a
        sbc hl,de
        jr nz,.wrong            ; the text with the number stays dark
        ld a,(ix+2)
        ld (right),a
.wrong: ld de,3
        add ix,de
        jr main
.add:   ld bc,$001B             ; 27 times 256 bytes
.a1:    ld a,(de)
        inc de
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        djnz .a1
        dec c
        jr nz,.a1
        ret

page:   ld (bank),a             ; first the variable, then the port: the interrupt restores it
        or $10
        ld bc,PAGING
        out (c),a
        ret

segment:                        ; the next part of the film
        ld hl,(playing)
        ld a,(hl)
        or a
        ret z                   ; the end: the last picture stays
        ld (film),a
        inc hl
        ld a,(hl)
        ld (hold),a
        ld (stay),a
        inc hl
        ld de,count
        ldi
        ldi
        ld de,place
        ldi
        ldi
        ld de,step
        ldi
        ldi
        ld (playing),hl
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
        ld a,(film)             ; 13
        or $10                  ; 7
        ld e,a                  ; 4: the dark picture
        or $08                  ; 7
        ld d,a                  ; 4: the lit one
        ld (screens),de         ; 20
        ld bc,PAGING            ; 10
        out (c),e               ; 12
        exx                     ; 4
        ld de,(place)           ; 20
        exx                     ; 4
        WAITLONG LINE0 + 32 - 10 - 119 - 105
        ; The interrupt comes up to 20 cycles late, because the main loop does not wait in HALT. Reads from slow memory remove this: in cycles 0 to
        ; 127 of a line the video chip holds a read until cycle 6 of a group of 8, behind that it does not. Each round takes away 8 cycles
        ld a,($4000)
        DUP 3
        WAITLONG 121 + 228 - 41 - 10
        ld a,($4000)
        WAITLONG 33 + 228 - 129 - 10
        ld a,($4000)
        EDUP
        WAITLONG (TOP - 6) * 228 + SHIFT
        ld bc,PAGING
        ld de,(screens)
        exx
        ld a,(de)               ; the first line: the same steps as at the end of each line routine
        inc de
        ld l,a
        ld h,high routines
        ld c,(hl)
        inc h
        ld h,(hl)
        ld l,c
        push hl
        exx
        ret
finish: call music
        ld hl,stay              ; the next picture
        dec (hl)
        jr nz,.film
        ld a,(hold)
        ld (hl),a
        ld hl,(count)
        dec hl
        ld (count),hl
        ld a,h
        or l
        jr nz,.step
        call segment
        jr .film
.step:  ld hl,(place)
        ld de,(step)
        add hl,de
        ld (place),hl
.film:  ld hl,(time)
        inc hl
        ld (time),hl
.text:  ld hl,(texts_)          ; a step of the texts?
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ex de,hl
        ld bc,(time)
        or a
        sbc hl,bc
        jr nz,.done
        ex de,hl
        ld c,(hl)               ; which text
        inc hl
        ld b,(hl)               ; which columns
        inc hl
        ld e,(hl)               ; what has to be true
        inc hl
        ld (texts_),hl
        ld a,(right)
        cp e
        jr c,.text
        ld a,b
        ld b,0
        ld hl,bases
        add hl,bc
        ld l,(hl)
        ld h,high band
        DUP 7
        ld (hl),a
        inc l
        inc l
        EDUP
        jr .text
.done:  ld a,(bank)
        or $10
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
bases:  DB low (band + 3), low (band + 4), low (band + 18), low (band + 19)

film:   DB 0
hold:   DB 0
stay:   DB 0
count:  DW 0
place:  DW 0
step:   DW 0
playing: DW order
texts_: DW texts
screens: DW 0
bank:   DB 0
busy:   DB 0
right:  DB 0
checksum: DW 0
done:   DW 0
dbg:    DB "DBG!"
time:   DW 0
overrun: DW 0
endline: DW 0
        DS 26
        ASSERT $ <= routines

        ; A line: 228 cycles. Begins 27 cycles before the line's first pair of cells is read. The writes to the port end at cycle 6 of a
        ; group of 8, where both emulators agree. Behind the picture the routine takes the byte of the next line and jumps to its routine
        MACRO NEXTLINE
        exx
        ld a,(de)
        inc de
        ld l,a
        ld h,high routines
        ld c,(hl)
        inc h
        ld h,(hl)
        ld l,c
        push hl
        exx
        ret
        ENDM
        MACRO ADDRESS n_,where_
here_   = $
        ORG routines + n_
        DB low where_
        ORG routines + 256 + n_
        DB high where_
        ORG here_
        ENDM
        MACRO LINEROUTINE n_,kind_,a_,b_
routine_n_:
        IF kind_ == 0
        WAIT 153
        ELSEIF kind_ == 1       ; the lit picture from a_ to b_
        WAIT 13 + 8 * a_
        out (c),d
        WAIT 8 * (b_ - a_) - 12
        out (c),e
        WAIT 128 - 8 * b_
        ELSE                    ; the lit picture except from a_ to b_
        WAIT 13
        out (c),d
        WAIT 8 * a_ - 12
        out (c),e
        WAIT 8 * (b_ - a_) - 12
        out (c),d
        WAIT 128 - 8 * b_ - 12
        out (c),e
        ENDIF
        NEXTLINE
        ADDRESS n_,routine_n_
        ENDM

        ORG routines + 512
        LINEROUTINES
toband: WAIT 153 - 18           ; a dark line in which the pointer changes from the film to the texts
        exx
        ld de,band
        exx
        NEXTLINE
        ADDRESS 254,toband
        ADDRESS 255,finish

        INCLUDE "dzx0_turbo.asm"
        INCLUDE "music.asm"
jobs:   JOBS
        ASSERT $ <= STACK - 64


        ORG $BF20
band:   DS 34                   ; the 33 lines of the texts, then 255
        ORG $BFBF
        jp irq

        ORG $7B40               ; behind the longest packed film
order:  ORDER
texts:  TEXTS
        ASSERT $ <= $7FF0
        ASSERT STAGE + LONGEST <= order

        SLOT 3
        PAGE 7
        ORG $C000
        INCBIN "light.bin"
        FILMS
