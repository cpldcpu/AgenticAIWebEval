; KELVIN: the twisted bar. Every picture line shows one of 192 ready-made slices: the TED's character position and its
; line counter are set anew for each line.
        .include "core.inc"
BASE    = 10                    ; $FF1E at the earliest arrival of the interrupt, and the way to the first line; found by tracing
LEAD    = 59
        .export rodinit, rodmove, rodcalc, rodirq, rodtest, rodsw, swf, rfr
        .import rodstep
        .exportzp rspd, rampn, rheat, rlim
        .zeropage
rang:   .res 2                  ; angle of the top line, 8.8, 256 = 90 degrees
rtw:    .res 2                  ; twist per line, 8.8
rbend:  .res 2
rspd:   .res 2                  ; turning, per frame
ramp:   .res 1                  ; twist: 0 = none, 1-3
rphase: .res 1
rampn:  .res 1
rheat:  .res 1                  ; heat of the bar, signed
rlim:   .res 1                  ; rows on show
rold    = $0360                 ; level of every row as it is on the screen
ra:     .res 2
rd:     .res 2
t3:     .res 3
TABS    = $4000                 ; the tables take the place of a plate
tlo     = TABS                ; angle -> position low, high, line in the row
thi     = TABS+$100
tsub    = TABS+$200
trow    = TABS+$300                ; the same angle, but never the last line of a row
i0      = TABS+$400+0
i1      = TABS+$400+24
i2      = TABS+$400+48
i3      = TABS+$400+72
i4      = TABS+$400+96
i5      = TABS+$400+120
i6      = TABS+$400+144
        .segment "CODE2"
rodinit:                        ; angle a -> slice a*3/4 -> row, line
        ldx #0
@l:     txa
        lsr
        sta z0                  ; a/2
        lsr
        clc
        adc z0                  ; 3a/4
        cmp #192
        bcc :+
        lda #191
:       pha
        and #7
        sta tsub,x
        pla
        lsr
        lsr
        lsr
        tay                     ; row
        lda rowl,y
        sta tlo,x
        lda rowh,y
        sta thi,x
        ldy tsub,x
        lda pair,y
        sta trow,x
        inx
        bne @l
        ldx #23
        lda #$ff
:       sta rold,x
        dex
        bpl :-
        lda #0
        sta ramp
        sta rampn
        sta rphase
        sta rlim
        sta rtw
        sta rtw+1
        sta rbend
        sta rbend+1
        rts
pair:   .byte 0,1,2,3,4,4,4,4
rowl:   .repeat 24, I
        .byte <(I*40)
        .endrepeat
rowh:   .repeat 24, I
        .byte >(I*40)
        .endrepeat

; per frame: the angles of all lines
.macro ONE dst
        lda ra
        adc rd
        sta ra
        tya
        adc rd+1
        tay
        clc
        sta dst,x
.endmacro
rod:    lda rtw                 ; the middle of the bar keeps its place: angle of the top = angle - 96 * twist
        sta z0
        lda rtw+1
        ldx #5
:       asl z0
        rol
        dex
        bne :-
        sta z1                  ; * 32
        lda rang
        sec
        sbc z0
        sta ra
        lda rang+1
        sbc z1
        sta ra+1
        asl z0
        rol z1                  ; * 64
        lda ra
        sec
        sbc z0
        sta ra
        lda ra+1
        sbc z1
        sta ra+1
        lda rtw
        sta rd
        lda rtw+1
        sta rd+1
        ldy ra+1
        ldx #23
        clc
@r:     ONE i0
        lda ra                  ; the line without a value of its own
        adc rd
        sta ra
        tya
        adc rd+1
        tay
        clc
        ONE i1
        ONE i2
        ONE i3
        ONE i4
        ONE i5
        ONE i6
        lda rd                  ; the twist changes from row to row
        adc rbend
        sta rd
        lda rd+1
        adc rbend+1
        sta rd+1
        clc
        dex
        bmi :+
        jmp @r
:       rts


.macro COLS c0, c1, ptr
        .repeat c1-c0+1, I
        ldy #c0+I
        sta (ptr),y
        .endrepeat
.endmacro
; per frame: movement
rodmove:
        lda rang
        clc
        adc rspd
        sta rang
        lda rang+1
        adc rspd+1
        sta rang+1
        inc rphase
        lda rphase
        and #$7f
        bne :+
        lda rampn               ; more twist only when the bar is straight
        sta ramp
:       lda ramp
        beq @end
        lda rphase              ; twist: a sine, five seconds long
        jsr sine
        ldy ramp
        jsr shl
        sta rtw+1
        lda z0
        sta rtw
        lda rphase              ; and it is stronger at one end than at the other
        asl
        jsr sine
        ldy #0
        cmp #$80
        bcc :+
        dey
:       sty rbend+1
        ldy ramp
        cpy #3
        bcs :+
        cmp #$80
        ror
        cmp #$80
        ror
:       sta rbend
@end:   rts

; all angles, and the rows whose temperature has changed
rodcalc: jsr rod
        inc rpar                ; even rows in one frame, odd rows in the next
        lda rpar
        and #1
        ora #22
        tax
@row:   stx z4
        lda #$fe                ; black
        cpx rlim
        bcs @cmp
        txa                     ; level: the heat of the whole bar and a wave that runs along it
        asl
        asl
        asl
        sbc fr
        sbc fr
        tay
        lda sintab,y
        clc
        adc #$80
        lsr
        lsr
        lsr
        lsr
        lsr                     ; 0-7
        clc
        adc rheat
        bpl :+
        lda #0
:       cmp #RLEV
        bcc @cmp
        lda #RLEV-1
@cmp:   cmp rold,x
        bne @new
        jmp @next
@new:   ldy swf                 ; the raster routine starts in line 0: rows that do not fit any more have to wait
        bne :+
        tay
        lda $ff1c
        lsr
        bcc @fits               ; line 204-255
        lda $ff1d
        cmp #<302
        bcc @fits
        jmp @next
@fits:  tya
:       sta rold,x
        cmp #$fe
        bne :+
        lda #RLEV
:       tax
        lda rlo_i,x
        sta z0
        lda rhu_i,x
        sta z1
        lda rlo_e,x
        sta z2
        lda rhu_e,x
        sta z3
        lda rlo_r,x
        sta z5
        lda rhu_r,x
        sta z6
        ldx z4
        lda mrowl,x
        sta ra
        sta rd
        lda mrowh,x
        sta ra+1
        ora #4
        sta rd+1
        lda z2                  ; three columns at the edges, ten inside
        COLS 0, 2, ra
        lda z5
        COLS 13, 15, ra
        lda z0
        COLS 3, 12, ra
        lda z3
        COLS 0, 2, rd
        lda z6
        COLS 13, 15, rd
        lda z1
        COLS 3, 12, rd
@next:  ldx z4
        dex
        dex
        bmi :+
        jmp @row
:
        rts
shl:    sta z0                  ; A signed -> A/z0 = A * 2^Y
        asl
        lda #0
        bcc :+
        lda #$ff
:       asl z0
        rol
        dey
        bne :-
        rts
sine:   tay                     ; -127..127
        lda sintab,y
        rts
rpar:   .byte 0
rfr:    .byte 0                 ; the frame that rodstep works on
swf:    .byte 0                 ; 1: this TED ignores the character position, the bar is drawn by the CPU
mrowl:  .repeat 24, I
        .byte <(COLOUR+I*40+12)
        .endrepeat
mrowh:  .repeat 24, I
        .byte >(COLOUR+I*40+12)
        .endrepeat
        .include "../gen/rod.inc"

.macro PUT ix                   ; 28 cycles
        ldy ix,x
        lda tlo,y
        sta $ff1b
        lda thi,y
        sta $ff1a
        lda tsub,y
        sta $ff1f
.endmacro
.macro WASTE n                  ; n cycles, n = 2 or more, 12 at a time by a call
        .if (n) >= 14
        jsr r12
        WASTE (n)-12
        .elseif (n) & 1
        bit $24
        .repeat ((n)-3)/2
        nop
        .endrepeat
        .else
        .repeat (n)/2
        nop
        .endrepeat
        .endif
.endmacro
.macro CTR v                    ; 6 cycles, right of the bar: the TED takes the next row of colours when the counter is 6 here
        lda #v
        sta $ff1f
.endmacro
r12:    rts
        .export rodirq
rodirq:                         ; raster interrupt in line 0
        WASTE 40
        lda $ff1e               ; where is the beam?
        sec
        sbc #BASE
        lsr
        lsr

        sta skip+1
skip:   bpl skip+2
        .res 14, $c9
        .byte $c5, $ea
        WASTE LEAD-6
        ldx #23
rl:     CTR 0
        ldy i0,x                ; line 3 of 8: a value that leaves room for the next one
        lda tlo,y
        sta $ff1b
        lda thi,y
        sta $ff1a
        lda trow,y
        sta $ff1f
        WASTE 23                ; lines 3 and 4 fetch the colours: only 25 cycles each
        lda t3
        sta $ff1b
        lda t3+1
        sta $ff1a
        lda t3+2
        sta $ff1f
        WASTE 31
        CTR 6
        PUT i2
        WASTE 31
        CTR 0
        PUT i3
        WASTE 31
        CTR 0
        PUT i4
        WASTE 31
        CTR 0
        PUT i5
        ldy i1-1,x              ; the value for the line after the next fetch, 25 cycles
        lda tlo,y
        sta t3
        lda thi,y
        sta t3+1
        lda tsub,y
        sta t3+2
        WASTE 6
        CTR 0
        PUT i6
        WASTE 24
        dex
        bmi :+
        jmp rl
:
        CTR 0
        lda #7                  ; the text row again
        WASTE 24
        sta $ff1f
        WASTE 8
        lda #<960
        sta $ff1b
        lda #>960
        sta $ff1a
        lda #<frameirq
        sta ivec
        lda #>frameirq
        sta ivec+1
        lda #FRAMELINE
        sta $ff0b
        jmp irqexit

; ---------------------------------------------------------------- without the trick
; Some TEDs (that of VICE 3.8, for one) do not take a new character position from $FF1A/$FF1B for the bitmap. Then the value written
; is gone one line later, and the bar is drawn by the CPU, in two to three frames, from the same slices.
T_SL    = $4540                 ; 16 columns of 192 slices
BLK     = $5140                 ; ready-made code, 97 bytes per row: one line, slice X, line Y
rodtest:
:       lda $ff1c
        lsr
        bcs :-
        lda $ff1d
        cmp #101                ; between two fetches, and far from the line that latches the position
        bne :-
        sei
        lda $ff1b
        tay
        eor #$55
        sta $ff1b
        sta t3
:       lda $ff1d
        cmp #103
        bne :-
        lda $ff1b
        sty $ff1b
        cli
        eor t3
        beq @ok
        jmp swinit
@ok:    rts

swinit: inc swf
        ldx #0                  ; angle -> slice
:       txa
        lsr
        sta t3
        lsr
        clc
        adc t3
        cmp #192
        bcc :+
        lda #191
:       sta tlo,x
        inx
        bne :--
        lda #<T_SL
        sta rd
        lda #>T_SL
        sta rd+1
        lda #$60                ; column 12
        sta t3
@col:   lda t3
        sta ra
        lda #>BMP1
        sta ra+1
        ldx #24
@row:   ldy #7
:       lda (ra),y
        sta (rd),y
        dey
        bpl :-
        lda ra
        clc
        adc #<320
        sta ra
        lda ra+1
        adc #>320
        sta ra+1
        lda #8
        jsr addrd
        dex
        bne @row
        lda t3
        clc
        adc #8
        sta t3
        cmp #$e0
        bne @col

        lda #<BLK               ; the code: 16 x LDA column,X  STA cell,Y
        sta rd
        lda #>BLK
        sta rd+1
        lda #$60
        sta ra
        lda #>BMP1
        sta ra+1
        ldx #24
@blk:   lda #<T_SL
        sta t3
        lda #>T_SL
        sta t3+1
        lda #16
        sta t3+2
@one:   ldy #5
        lda ra+1
        sta (rd),y
        dey
        lda ra
        sta (rd),y
        dey
        lda #$99
        sta (rd),y
        dey
        lda t3+1
        sta (rd),y
        dey
        lda t3
        sta (rd),y
        dey
        lda #$bd
        sta (rd),y
        lda #6
        jsr addrd
        lda t3
        clc
        adc #192
        sta t3
        bcc :+
        inc t3+1
:       lda ra
        clc
        adc #8
        sta ra
        bcc :+
        inc ra+1
:       dec t3+2
        bne @one
        ldy #0
        lda #$60
        sta (rd),y
        lda #1
        jsr addrd
        lda ra
        clc
        adc #<(320-128)
        sta ra
        bcc :+
        inc ra+1
:       dex
        bne @blk
        rts
addrd:  clc
        adc rd
        sta rd
        bcc :+
        inc rd+1
:       rts

.macro LINE ix, n, next
        ldy ix,x
        ldx tlo,y
        .ifnblank next
        inx
        cpx #192
        bcc :+
        ldx #0
:
        .endif
        ldy #n
        jsr swgo
        ldx t3
.endmacro
rodsw:  inc rfr                 ; make up for the frames that went by
        jsr rodstep
        lda rfr
        cmp fr
        bne rodsw
        jsr rodcalc
        lda rlim
        bne :+
        rts
:       sta t3+1
        lda #<BLK
        sta swgo+1
        lda #>BLK
        sta swgo+2
        ldx #23
        stx t3
@row:   LINE i0, 0
        LINE i0, 1, next
        LINE i1, 2
        LINE i2, 3
        LINE i3, 4
        LINE i4, 5
        LINE i5, 6
        LINE i6, 7
        lda swgo+1
        clc
        adc #97
        sta swgo+1
        bcc :+
        inc swgo+2
:       dec t3
        ldx t3
        dec t3+1
        beq @end
        jmp @row
@end:   rts
swgo:   jmp BLK
