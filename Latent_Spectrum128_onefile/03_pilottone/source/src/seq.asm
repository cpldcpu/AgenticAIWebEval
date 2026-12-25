; ---- start and sequence. A bar of the music has 96 frames
start:  ld sp,STACK
        ld a,4
        call setbank
        ld hl,TBITS * 256       ; the tower's rows and edges
        ld de,TROWS
        ld bc,1024
        ldir
        ld hl,TEDGES * 256
        ld de,TLEFT * 256
        ld bc,128
        ldir
        ld hl,NOVEIL
        ld de,NOVEIL + 1
        ld bc,191
        ld (hl),0
        ldir
        ld a,7                  ; screen 7: all cyan. Screen 5 comes from the tape: all dots set, rows in red and cyan
        call setbank
        ld hl,$C000
        ld de,$C001
        ld bc,6143
        ld (hl),$FF
        ldir
        ld hl,$D800
        ld a,5
        call colour
        ld hl,0                 ; the title
        ld bc,STRIPS1
        call text
        ld hl,pilot
        call belt
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        ld hl,records
        ld de,1 * 256 + 0
        ld bc,384
        call setrec
        ld hl,irq_open
        ld (handler),hl
        im 2
        ei
        halt
        halt
        ld hl,$5800             ; now screen 5 can become all red
        ld a,2
        call colour

        ; bar 4: the band gets narrower and rolls up
        ld hl,films
        ld a,0
        ld bc,FILM1
        call setfilm
        ld a,RED
        ld (lineA),a
        ld a,CYAN ^ RED
        ld (lineB),a
        ld c,4
        call seek
        ld hl,irq_film
        ld (chain),hl
        ld de,4 * 96 + 2
        call until
        call clearbuf
        ; bar 7: the cylinder, live
        ld de,(4 + 3) * 96
        ld hl,sc_cylinder
        call handover
        ; bar 11: flattens into the square
        ld hl,sc_cylinder0
        call tolines
        ld hl,films + 32 * FILM1
        ld a,0
        ld bc,FILM2
        ld de,11 * 96 + 14
        call startfilm
        ; bar 12: the cube, the tower, the ribbon, the ring, the tunnel
        ld de,12 * 96
        ld hl,sc_cube
        call handover
        ld hl,sc_tower
        ld b,4
.live1: push bc
        call scene
        pop bc
        djnz .live1
        ; bar 50: data. Black, then stripes in blue and yellow
        call blank
        call show
        call blank
        ld a,7
        call setbank
        ld hl,$C000
        ld de,$C001
        ld bc,6143
        ld (hl),$FF
        ldir
        ld hl,$4000
        ld de,$4001
        ld bc,6143
        ld (hl),$FF
        ldir
        ld hl,YELLOW * 256 + BLUE
        ld (belt.first),hl
        ld hl,databits
        call belt
        ld hl,records + 384 * 16
        ld de,1 * 256 + 0
        ld bc,278
        call setrec
        ld a,1
        ld (rowA),a
        ld a,6
        ld (rowB),a
        ld de,50 * 96 + 10
        call until
        ld hl,irq_open
        ld (handler),hl
        ; bar 53: they lie down
        ld hl,films2 + 32 * FILM3
        ld a,6
        ld bc,FILM4
        call setfilm
        ld a,BLUE
        ld (lineA),a
        ld a,YELLOW ^ BLUE
        ld (lineB),a
        ld c,53
        call seek
        ld hl,irq_film
        ld (chain),hl
        ld de,53 * 96 + 2
        call until
        call clearbuf
        ; bar 54: the hills, the cassette, the cube again
        ld de,54 * 96
        ld hl,sc_hills
        call handover
        ld hl,sc_tape
        call scene
        ld hl,sc_cube2
        call scene
        ; bar 74: back into the band
        ld a,RED
        ld (lineA),a
        ld a,CYAN ^ RED
        ld (lineB),a
        ld hl,sc_cube0
        call tolines
        ld hl,films2
        ld a,6
        ld bc,FILM3
        ld de,74 * 96 + 14
        call startfilm
        ld de,78 * 96 - 18      ; bar 78: the border opens, the names, the stripes slow down and stop
        call until
        ld hl,STRIPS1
        ld bc,STRIPS2
        call text
        ld hl,CYAN * 256 + RED
        ld (belt.first),hl
        ld hl,pilot
        call belt
        ld hl,records2
        ld de,7 * 256 + 0
        ld bc,480
        call setrec
        ld hl,irq_open
        ld (chain),hl
        jr $

; ---- helpers of the sequence
colour: ld d,h                  ; 768 attributes (HL) = A
        ld e,l
        inc de
        ld bc,767
        ld (hl),a
        ldir
        ret
until:  halt                    ; wait for frame DE
        ld hl,(time)
        or a
        sbc hl,de
        jr c,until
        ret
clearbuf: ld hl,CB              ; the buffers of the live scenes have to be empty
        ld de,CB + 1
        ld bc,4095
        ld (hl),0
        ldir
        ld hl,SB
        ld de,SB + 1
        ld bc,4095
        ld (hl),0
        ldir
        ret
text:   push bc                 ; BC bytes from the strips, offset HL
        ld a,0
        call setbank
        pop bc
        ld de,letters
        add hl,de
        ld de,STRIPS
        ldir
        ret
belt:   ld de,BELT              ; pattern (HL): pieces of lines, + 128 for the second colour, 0 ends; three times 256 lines are more than enough
.n:     ld a,(hl)
        inc hl
        or a
        jr z,.copy
        ld b,a
        res 7,b
        rlca
        ld a,(.first)
        jr nc,.p
        ld a,(.first+1)
.p:     ld (de),a
        inc de
        djnz .p
        jr .n
.copy:  ld hl,BELT
        ld bc,512
        ldir
        ld hl,VEIL
        ld de,VEIL + 1
        ld bc,287
        ld (hl),0
        ldir
        ret
.first: DB RED,CYAN
pilot:  DUP 8
        DB 16,16 + 128
        EDUP
        DB 0
databits EQU bits
setrec: ld (rec_at),hl          ; records at HL, bank D, BC of them
        ld a,d
        ld (rec_bank),a
        ld (rec_count),bc
        ret
startfilm: push de              ; film at HL, bank A, BC pictures, first picture in frame DE + 1
        call setfilm
        pop de
        call until
        ld hl,irq_film
        ld (handler),hl
        halt                    ; from here on lines hide the change
        jp solidX
setfilm: ld (film_at),hl
        ld (film_bank),a
        ld (film_count),bc
        ld hl,0
        ld (chain),hl
        ret
seek:   ld a,3                  ; the player goes to bar C
        call setbank
        call music_seek
        ret

; a scene (HL) follows a film without a cut: its first picture looks like the last one of the film. It is drawn on screen 7, where only the lines of
; the second colour are being shown, and there it looks the same
handover: push de
        ex de,hl
        ld bc,-22
        add hl,bc
        ld (gate),hl
        ld bc,-26
        add hl,bc
        ex de,hl
        push hl
        call until
        pop hl
        call setscene
        push hl
        ld a,$C0
        ld (hidden),a
        ld a,4
        call setbank
        ld hl,(routine)
        call jphl
        ld hl,ranges + OLD + 64
        ld de,ranges + OLD
        ld bc,64
        ldir
        pop bc
        pop de
        push bc
        push de
        call until
        ld a,$18                ; show screen 7
        ld (screen),a
        ld a,4
        call setbank
        ld a,$40
        ld (hidden),a
        ld hl,irq_live
        ld (handler),hl
        pop hl
        inc hl
        inc hl
        ld a,(pace)
        ld e,a
        ld d,0
        add hl,de
        ld (due),hl
        ld hl,1
        ld (pic),hl
        pop hl
        push hl
        jp scene.picture
jphl:   jp (hl)

; from a live scene to a film: the scene's last look on both screens, then screen 5 only in the first colour, screen 7 only in the second one.
; HL: a scene of two pictures that are the same
tolines: call scene
        call show.none
        ld a,4                  ; black cells on both screens: no dots, but the colour is there for the time when the shape grows
        call setbank
        jp clean

; a scene: routine, pictures, frames per picture, colours. HL goes to the next one
setscene: ld de,routine
        ld bc,8
        ldir
        push hl
        ld hl,0
        ld (pic),hl
        ld a,(inner)
        ld b,a
        and 7
        ld (ink),a
        ld a,b
        rrca
        rrca
        rrca
        and 7
        ld (paper),a
        ld hl,ranges + OLD      ; the screens are empty
        ld b,2
.o:     ld a,16
        DUP 32
        ld (hl),a
        inc l
        EDUP
        xor a
        DUP 32
        ld (hl),a
        inc l
        EDUP
        dec b
        jp nz,.o
        pop hl
        ret
scene:  call setscene
        push hl
.picture: ld hl,(pic)
        ld a,h
        or a
        jr nz,.go
        ld a,l
        cp 2
        call c,blank            ; the first two pictures: nothing of the last scene stays
.go:    ld hl,(routine)
        call jphl
        call show
        ld hl,(pic)
        inc hl
        ld (pic),hl
        ld de,(pics)
        or a
        sbc hl,de
        jr c,.picture
        pop hl
        ret

show:   ld a,1                  ; the picture is finished; go on when it is on the screen
        ld (ready),a
.w:     ld a,(ready)
        or a
        jr nz,.w
.none:  ret

; attributes of the hidden screen: black
blank:  ld a,(hidden)
        rlca
        call c,bank7
        ld (.sp+1),sp
        ld a,(hidden)
        add a,$1B
        ld h,a
        ld l,0
        ld sp,hl
        ld hl,0
        ld b,24
.b:     DUP 16
        push hl
        EDUP
        djnz .b
.sp:    ld sp,0
        jp bank4


        MACRO SCENE routine_,pictures_,pace_,colours_
        DW routine_,pictures_
        DB pace_,colours_,0,0
        ENDM
sc_cylinder: SCENE cylinder,96,4,$15
sc_cylinder0: SCENE cylinder0,2,4,$15
sc_cube: SCENE cube1,256,3,$15
sc_tower: SCENE tower,256,3,$15
        SCENE ribbon,256,3,$15
        SCENE ring,144,4,$15
        SCENE tunnel,192,4,$15
sc_hills: SCENE hills,256,3,$0E
sc_tape: SCENE tape,192,4,$0E
sc_cube2: SCENE cube2,128,3,$15
sc_cube0: SCENE cube0,2,3,$15
        INCLUDE "films.inc"
