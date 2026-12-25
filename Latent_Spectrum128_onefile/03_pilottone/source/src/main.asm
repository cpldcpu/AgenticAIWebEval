; PILOT TONE, a demo for the original ZX Spectrum 128 by Latent: prototype
; 1. The stripes of a loading tape run through the border and the picture. One screen is all red, the other one all cyan; on every line the
;    program chooses one of them and the colour of the border.
; 2. The border goes black, the stripes get narrower, roll up into a cylinder and flatten into a square. Positions come from film.bin.
; 3. The square is the front of a cube. From here on everything is calculated live (cube.asm), three frames per picture.
; Bank 2: program, buffers, tables. Bank 5, $6000: music. Bank 0: film
PAGING  EQU $3FFD               ; $7FFD without delay
LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
STACK   EQU $9F00
RED     EQU $12                 ; for the paging port and the border: screen 5 (red) and bank 2; 2 is also the colour red
CYAN    EQU $1D                 ; screen 7 (cyan) and bank 5; 5 is cyan
FRAMES  EQU 480                 ; pictures of the film
PACE    EQU 3                   ; frames per picture of the cube
        INCLUDE "wait.asm"
        INCLUDE "tables.inc"
BELT    EQU $A000               ; stripes, 16 lines each, 352 lines
VEIL    EQU $A200               ; 7: the border shows them, 0: it is black. 288 lines
NOVEIL  EQU $BB00               ; 192 times 0
LIST    EQU $BA00               ; the lines of the film's picture

        ORG $8000
start:  ld sp,STACK
        ld a,$17                ; screen 7: all cyan. Screen 5 comes from the tape: all dots set, rows in red and cyan
        ld bc,PAGING
        out (c),a
        ld hl,$C000
        ld de,$C001
        ld bc,6143
        ld (hl),$FF
        ldir
        ld hl,$D800
        ld de,$D801
        ld bc,767
        ld (hl),5
        ldir
        ld hl,BELT
        ld c,11
.b1:    ld b,16
.b2:    ld (hl),RED
        inc hl
        djnz .b2
        ld b,16
.b3:    ld (hl),CYAN
        inc hl
        djnz .b3
        dec c
        jr nz,.b1
        ld hl,VEIL
        ld de,VEIL + 1
        ld bc,287
        ld (hl),0
        ldir
        ld hl,NOVEIL
        ld de,NOVEIL + 1
        ld bc,191
        ld (hl),0
        ldir
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        im 2
        call music_init
        ei
        halt                    ; one frame without lines, then the first screen can become red all over
        halt
        ld hl,$5800
        ld de,$5801
        ld bc,767
        ld (hl),2
        ldir
.wait:  halt                    ; the interrupt does everything
        ld hl,(time)
        ld de,LAST
        or a
        sbc hl,de
        jr c,.wait

        ; the last picture of the film stays on the screen: the same square as the cube's first picture, on screen 7, where only its cyan lines
        ; are being shown. So drawing it is not seen
        ld hl,CB
        ld de,CB + 1
        ld bc,4095
        ld (hl),0
        ldir
        ld a,$C0
        ld (hidden),a
        call angles
        call cube
        ld hl,ranges + 96       ; screen 5 holds the same square
        ld de,ranges + 64
        ld bc,32
        ldir
        ld hl,number
        inc (hl)
        halt                    ; switch over between two pictures
        ld a,$1F
        ld bc,PAGING
        out (c),a
        ld (page_),a
        ld hl,irq_cube
        ld (handler),hl
        ld a,$40
        ld (hidden),a

turn:   call angles
        ld hl,(time)
        ld (began),hl
        call cube
        ld hl,(time)
        ld de,(began)
        or a
        sbc hl,de
        ld a,(slowest)
        cp l
        jr nc,.fast
        ld a,l
        ld (slowest),a
.fast:  ld a,1
        ld (ready),a
.w:     ld a,(ready)
        or a
        jr nz,.w
        ld hl,number
        inc (hl)
        jr turn

angles: ld a,(number)           ; the angles of this picture
        ld b,a
        add a,a
        add a,b
        ld (ang_a),a
        ld a,b
        add a,b
        ld l,a
        ld h,SIN
        ld a,(hl)
        ld c,52
        call points.scale       ; A * 52 / 256
        sub 64
        ld (ang_b),a
        ret
; ---- interrupts
; IXL lines: (HL) for the paging port, also (DE) and-ed for the border. Both writes lie between the right and the left border
        MACRO LINES
.l:     ld a,(hl)
        inc hl
        out (c),a
        ex de,hl
        and (hl)
        inc hl
        ex de,hl
        out ($FE),a
        push de
        push hl
        WAIT 228 - 57 - 18 - 42
        pop hl
        pop de
        dec ixl
        jp nz,.l
        ENDM

irq:    ld (irq_out.hl_+1),hl   ; the cube uses the stack for its data, and what the interrupt leaves there has to be zero again
        pop hl
        ld (irq_out.ret_+1),hl
        ld (irq_out.sp_+1),sp
        ld hl,0
        push hl
        ld sp,ISTACK
        push af
        push bc
        push de
        push ix
        ld hl,(time)
        inc hl
        ld (time),hl
        ld hl,(handler)
        jp (hl)
irq_end: ld a,(page_)
        ld bc,PAGING
        out (c),a
irq_out: pop ix
        pop de
        pop bc
        pop af
.hl_:   ld hl,0
.sp_:   ld sp,0
        ei
.ret_:  jp 0

irq_open:
        WAITLONG LINE0 - 48 * 228 - 75 - 150 + 65 - 228 + 15
        ld hl,(belt)
        ld de,VEIL
        ld ixl,144
        ld bc,PAGING
        LINES
        ld ixl,144              ; 11 cycles later: both writes are still beside the picture
        LINES
        xor a
        out ($FE),a
        call opening
        jp irq_end

; after the lines of the opening: 8 lines of time
opening: ld de,(time)
        ld hl,-OPEN             ; the border opens from the top, four lines per frame
        add hl,de
        jr nc,.end
        ld bc,-72
        ld a,h
        or a
        jr nz,.roll
        ld a,l
        cp 72
        ld c,7
        jr c,.veil
.roll:  ld hl,-ROLL             ; then the stripes roll, one line every two frames
        add hl,de
        srl h
        rr l
        ld a,l
        add a,16
        and 31
        ld l,a
        ld h,high BELT
        ld (belt),hl
        ld hl,-CLOSE            ; and the border closes
        add hl,de
        jr nc,.end
        ld a,l
        ld c,0
        cp 72
        jr c,.veil
        ld a,1                  ; over: the film begins
        ld (tone_on),a
        ld hl,irq_film
        ld (handler),hl
        ret
.veil:  ld l,a                  ; lines 4 A to 4 A + 3
        ld h,0
        add hl,hl
        add hl,hl
        ld de,VEIL
        add hl,de
        DUP 4
        ld (hl),c
        inc hl
        EDUP
.end:   ld a,(tone_on)          ; the loading tone: 1773450 / 16 / 133 = 833 Hz
        or a
        ret nz
        ld hl,(time)
        ld a,l
        cp OPEN
        ret c
        ld (tone_on),a
        ld hl,tone
.t:     ld a,(hl)
        cp 255
        ret z
        ld bc,$FFFD
        out (c),a
        inc hl
        ld a,(hl)
        inc hl
        ld b,$BF
        out (c),a
        jr .t
tone:   DB 0,low 133,1,0,7,$3E,8,11,255
OPEN    EQU 20
ROLL    EQU 92
CLOSE   EQU 300
LAST    EQU CLOSE + 72 + FRAMES + 4

; ---- interrupt of the film
irq_film: ld a,$10              ; the list of lines, always in the same time: 16 pieces, 192 lines
        ld bc,PAGING
        out (c),a
        ld hl,(film_at)
        ld de,LIST
        ld ixl,16
.run:   ld a,(hl)
        inc hl
        add a,a
        ld b,a
        sbc a,a
        and RED ^ CYAN
        xor RED
        srl b
.fill:  ld (de),a
        inc e
        djnz .fill
        dec ixl
        jp nz,.run
        ld (ops),hl
        WAITLONG LINE0 - 75 - 125 - 6010 - 40 + 228 + 10
        ld hl,LIST
        ld de,NOVEIL
        ld ixl,192
        ld bc,PAGING
        LINES
        call apply              ; cut an edge, clear lines
        ld hl,(count)
        ld a,h
        or l
        jr z,.last
        dec hl
        ld (count),hl
        ld hl,(film_at)
        ld de,24
        add hl,de
        ld (film_at),hl
.last:  call music

        jp irq_end

apply:  ld a,$10
        ld bc,PAGING
        out (c),a
        ld hl,(ops)
        ld de,op
        ld bc,8
        ldir
        ld a,$17
        ld bc,PAGING
        out (c),a
        ld a,(op)
        inc a
        call nz,edge
        ld hl,op + 4
        ld b,4
.c:     ld a,(hl)
        inc hl
        inc a
        jr z,.n
        dec a
        push hl
        push bc
        call clearline
        pop bc
        pop hl
.n:     djnz .c
        ret
clearline: ld e,a               ; line A on both screens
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
        call .one
        set 7,h
.one:   xor a
        push hl
        DUP 31
        ld (hl),a
        inc l
        EDUP
        ld (hl),a
        pop hl
        ret
edge:   ld a,(op + 2)           ; one column of cells on both screens, all lines get the mask
        ld d,a
        rrca
        rrca
        rrca
        and $E0
        ld hl,op
        add a,(hl)
        ld l,a
        ld a,d
        and $18
        or $40
        ld h,a
        ld a,(op + 1)
        ld c,a
        ld a,(op + 3)
        ld b,a
        and $7F
        ld ixl,a
        bit 7,b
        push hl
        push ix
        jr nz,.and
        call .full
        pop ix
        pop hl
        set 7,h
.full:  DUP 8
        ld (hl),c
        inc h
        EDUP
        ld a,l
        add a,32
        ld l,a
        jr c,.f1
        ld a,h
        sub 8
        ld h,a
.f1:    dec ixl
        jr nz,.full
        ret
.and:   call .part
        pop ix
        pop hl
        set 7,h
.part:  DUP 8
        ld a,(hl)
        and c
        ld (hl),a
        inc h
        EDUP
        ld a,l
        add a,32
        ld l,a
        jr c,.p1
        ld a,h
        sub 8
        ld h,a
.p1:    dec ixl
        jr nz,.part
        ret

; ---- interrupt of the cube
irq_cube:
        ld hl,since
        inc (hl)
        ld a,(hl)
        cp PACE
        jr c,.no
        ld a,(ready)
        or a
        jr nz,.flip
        ld hl,(overrun)         ; the picture is not ready in time
        inc hl
        ld (overrun),hl
        jr .no
.flip:  ld (hl),0
        xor a
        ld (ready),a
        ld a,(hidden)
        ld c,a
        xor $80
        ld (hidden),a
        ld a,c                  ; the finished screen: $40 -> 0, $C0 -> 8
        rlca
        and 1
        rlca
        rlca
        rlca
        or $17
        ld bc,PAGING
        out (c),a
        ld hl,(shown)
        inc hl
        ld (shown),hl
.no:    ld hl,(bars)            ; the part with the cube is played again and again
        dec hl
        ld (bars),hl
        ld a,h
        or l
        jr nz,.play
        ld hl,768
        ld (bars),hl
        ld hl,loop_a
        ld (voices+V_ORDER),hl
        ld hl,loop_b
        ld (voices+V_SIZE+V_ORDER),hl
        ld hl,loop_c
        ld (voices+2*V_SIZE+V_ORDER),hl
.play:  call music
        jp irq_out
        DS 60
ISTACK:
handler: DW irq_open
tone_on: DB 0
page_:  DB $17
belt:   DW BELT + 16
film_at: DW $C000
count:  DW FRAMES - 1
ops:    DW 0
op:     DS 8
bars:   DW 768 + 5
ready:  DB 0
since:  DB 0
number: DB 0
dbg:    DB "DBG!"
time:   DW 0
overrun: DW 0
endline: DW 0
began:  DW 0
shown:  DW 0
slowest: DB 0

        INCLUDE "cube.asm"
        ASSERT $ <= STACK - 64
        ORG $BFBF
        jp irq

        ORG $6000
        INCLUDE "music.asm"
        ASSERT $ <= $7FF0
        SLOT 3
        PAGE 0
        ORG $C000
        INCBIN "film.bin"
