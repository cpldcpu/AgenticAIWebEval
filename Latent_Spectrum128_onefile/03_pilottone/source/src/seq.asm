; ---- start and sequence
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
        ld hl,CB
        ld de,CB + 1
        ld bc,4095
        ld (hl),0
        ldir
        ld hl,SB
        ld de,SB + 1
        ld bc,4095
        ld (hl),0
        ldir
        ld hl,$BE00             ; 257 times $BF: every value on the bus leads to $BFBF
        ld de,$BE01
        ld bc,256
        ld (hl),$BF
        ldir
        ld a,$BE
        ld i,a
        call music_init
        im 2
        ei

        ld hl,scenes
sequence: ld c,(hl)             ; routine, pictures, frames per picture, colours
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        or c
        jr z,$
        ld (.scene+1),bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld (pics),bc
        ld a,(hl)
        inc hl
        ld (pace),a
        ld a,(hl)
        inc hl
        ld (inner),a
        ld b,a
        and 7
        ld (ink),a
        ld a,b
        rrca
        rrca
        rrca
        and 7
        ld (paper),a
        push hl
        ld hl,0
        ld (pic),hl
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
.picture: ld hl,(pic)
        ld a,h
        or a
        jr nz,.scene
        ld a,l
        cp 2
        call c,blank            ; the first two pictures: nothing of the last scene stays
.scene: call 0
        call show
        ld hl,(pic)
        inc hl
        ld (pic),hl
        ld de,(pics)
        or a
        sbc hl,de
        jr c,.picture
        pop hl
        jp sequence

show:   ld a,1                  ; the picture is finished; go on when it is on the screen
        ld (ready),a
.w:     ld a,(ready)
        or a
        jr nz,.w
        ret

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

; ---- interrupt
irq:    ld (irq_out.hl_+1),hl   ; the scenes use the stack for their data, and what the interrupt leaves there has to be zero again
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
irq_end: ld a,(bank)
        ld hl,screen
        or (hl)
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

irq_live: ld hl,(time)          ; is it time for the next picture?
        ld de,(due)
        or a
        sbc hl,de
        jp m,.play
        ld a,(ready)
        or a
        jr nz,.flip
        ld hl,(overrun)         ; it is not finished
        inc hl
        ld (overrun),hl
        jr .play
.flip:  xor a
        ld (ready),a
        ld a,(pace)
        ld l,a
        ld h,0
        add hl,de
        ld (due),hl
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
        or $10
        ld (screen),a
        ld hl,(shown)
        inc hl
        ld (shown),hl
.play:  call music
        jp irq_end

        DS 100
STACK:
        DS 60
ISTACK:
handler: DW irq_live
ready:  DB 0
pace:   DB 3
pic:    DW 0
pics:   DW 0
due:    DW 10
dbg:    DB "DBG!"
time:   DW 0
overrun: DW 0
endline: DW 0
shown:  DW 0

        MACRO SCENE routine_,pictures_,pace_,colours_
        DW routine_,pictures_
        DB pace_,colours_
        ENDM
scenes:
        SCENE cylinder,96,4,$15
        SCENE cube,256,3,$15
        SCENE tower,256,3,$15
        SCENE ribbon,256,3,$15
        SCENE ring,144,4,$15
        SCENE tunnel,192,4,$15
        SCENE hills,256,3,$0E
        SCENE tape,192,4,$0E
        DW 0
