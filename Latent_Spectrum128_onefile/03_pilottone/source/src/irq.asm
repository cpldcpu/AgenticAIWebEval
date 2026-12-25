; The interrupts and the variables of the sequence
BELT    EQU CB                  ; pattern of the stripes, 256 lines and the beginning again; only while nothing is calculated live
VEIL    EQU CB + $300           ; 7: the border shows them, 0: it is black. 288 lines
STRIPS  EQU SB                  ; columns of a text, 32 bytes each
LIST    EQU $BB00               ; the lines of a film's picture
NOVEIL  EQU $BC00               ; 192 times 0
RED     EQU $12                 ; for the paging port and the border: screen 5 and bank 2; 2 is also the colour red
CYAN    EQU $1D                 ; screen 7 and bank 5; 5 is cyan
BLUE    EQU $11
YELLOW  EQU $1E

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

irq_open:                       ; the whole television picture: 288 lines, 48 of them above the screen
        call open_pre
        WAITLONG LINE0 - 48 * 228 - 373 - 1135 + 228
        ld hl,(belt_at)
        ld de,VEIL
        ld bc,PAGING
        ld ixl,144
        LINES
        ld ixl,144              ; 11 cycles later: both writes are still beside the picture
        LINES
        call open_ops
        jp irq_end

irq_film: ld a,(film_bank)      ; the list of lines, always in the same time: 16 pieces, 192 lines
        or $10
        ld bc,PAGING
        out (c),a
        ld hl,(lineA)           ; L: first colour, H: difference
        ld (.colours+1),hl
        ld hl,(film_at)
        ld de,LIST
        ld ixl,16
.run:   ld a,(hl)
        inc hl
        add a,a
        ld b,a
        sbc a,a
        push hl
.colours: ld hl,0
        and h
        xor l
        pop hl
        srl b
.fill:  ld (de),a
        inc e
        djnz .fill
        dec ixl
        jp nz,.run
        ld (ops),hl
        WAITLONG LINE0 - 75 - 125 - 6010 - 40 + 228 + 10 - 16 * 28 - 60 + 64
        ld hl,LIST
        ld de,NOVEIL
        ld ixl,192
        ld bc,PAGING
        LINES
        call film_ops
        jp irq_end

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
.play:  call play
        jp irq_end
play:   ld a,3
        ld hl,screen
        or (hl)
        ld bc,PAGING
        out (c),a
        jp music

        DS 60
STACK:
        DS 50
ISTACK:
handler: DW 0
chain:  DW 0                    ; the handler that follows when film or records are over
ready:  DB 0
due:    DW 0
routine: DW 0                   ; in this order: a scene
pics:   DW 0
pace:   DB 3
inner:  DB 2 * 8 + 5            ; colours of a cell inside the object
        DB 0,0
pic:    DW 0
belt_at: DW BELT + 208
rec_at: DW 0
rec_count: DW 0
rec_bank: DB 0
film_at: DW 0
film_count: DW 0
film_bank: DB 0
lineA:  DB 0                    ; in this order
lineB:  DB 0
rowA:   DB 0
rowB:   DB 0
ops:    DW 0
gate:   DW 0                    ; nothing is drawn before this frame
dbg:    DB "DBG!"
time:   DW 0
overrun: DW 0
endline: DW 0
shown:  DW 0

