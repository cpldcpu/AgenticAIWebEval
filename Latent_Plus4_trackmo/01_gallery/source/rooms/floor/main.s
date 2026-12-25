; Mosaic floor: in one frame all lines are cuts through a repeating tile at one slope, so 20 ready-made lines and a free
; start in them (row pointer $FF1A/$FF1B for cells, $FF07 for dots) make the picture. 48 slopes, 152 lines, 50 pictures per second.
        .include "room.inc"
        .export enter
N       = 152
Y0      = 20
LL      = $0400                 ; for each line, index N ... 1: row pointer, line in the row, dots, $FF06
SS      = $0500
FF      = $0600
D06     = $0700
XX      = $0800
RO      = $0900                 ; stored line -> place in its bitmap: cells, line in the row; the second page for odd slopes
SU      = $0B00
CE      = $0D00                 ; dots -> cells
FN      = $0D80                 ; dots -> $FF07
C15O    = $0E00                 ; the two colours of the lines in full light
C16O    = $0F00
        .ifndef BASE
BASE    = 96
        .endif
        .ifndef LEAD
LEAD    = 12
        .endif
.macro WRAP n                  ; a whole tile further
        .ident(.sprintf("w%d",n)): tay
        clc
        lda xl
        adc wl
        sta xl
        tya
        adc wh
        sta xh
        tay
        clc
        lda kl0
        adc jl
        sta kl0
        lda kh
        adc jh
        sta kh
        tya                     ; carry is clear
        clc
        jmp .ident(.sprintf("b%d",n))
.endmacro
        .zeropage
t:      .res 1
ln:     .res 1
tm:     .res 1
sl:     .res 1                  ; copied from the stream: slope, x0, k, steps
xl:     .res 1
xh:     .res 1
kl0:    .res 1
kh:     .res 1
dd:     .res 1
first:  .res 1
wl:     .res 1                  ; the wrap
wh:     .res 1
jl:     .res 1
jh:     .res 1
pt:     .res 2
v12:    .res 1
v1a:    .res 1
fade:   .res 1                  ; 0-8: brightness taken away
still:  .res 1                  ; 1: the floor does not turn, the light goes on or off
fd:     .res 1
seg:    .res 1
sc:     .res 1
        .segment "LOW"
S1:     .incbin "floor_s1.bin"
S1E:
        .segment "MA"
        .incbin "floor_maps.bin", 0, $6000
        .segment "MB"
        .incbin "floor_maps.bin", $6000
        .res 320, 0             ; empty cells for the line above the window
        .segment "S3"
S3:     .incbin "floor_s3.bin"
S3E:
        .segment "T8"
CMAP:   .res 40, 0
PL:     .incbin "floor_PL.bin"
PH:     .incbin "floor_PH.bin"
JL:     .incbin "floor_JL.bin"
JH:     .incbin "floor_JH.bin"
        .segment "T9"
C15T:   .incbin "floor_C15.bin"
C16T:   .incbin "floor_C16.bin"
LP:     .incbin "floor_LP.bin"
CMAPH:  .res 40, 0
DXL:    .incbin "floor_DXL.bin"
DXH:    .incbin "floor_DXH.bin"
DKL:    .incbin "floor_DKL.bin"
DKH:    .incbin "floor_DKH.bin"
S2:     .incbin "floor_s2.bin"
S2E:
; ---------------------------------------------------------------- the picture
        .segment "PAGED"
kl:     ldy XX,x                ; 65 cycles; carry stays clear
        lda CE,y
        adc LL,x
        sta $ff1b
        lda D06,x               ; no colours in the next line
        sta $ff06
k6:     ldy C16T,x
k5:     lda C15T,x
        sty $ff1f               ; right of the picture: not 6 or 7, or the TED moves the row pointer on (the hue is 13)
        sta $ff15
        sty $ff16
        lda FF,x
        sta $ff07
        lda SS,x
        sta $ff1f
        dex
        bne kl
        jmp kend
        .assert >kl = >*, error, "page"
irq:    SAVE
        lda $ff1d
        cmp #6
        bcc :+
        jmp late
:       lda #>CMAP
        sta $ff14
        lda #$38                ; empty cells above the window
        ora fh
        sta $ff12
        lda #$7c
        sta $ff06
        lda #0
        sta $ff15               ; the line above the window is empty: black
        sta $ff1a
        sta $ff1b
        lda #7
        sta ln
frow:   clc                     ; no colours before line 15
        adc #6
        and #7
        ora #$78
        sta tm
        lda ln
:       cmp $ff1d
        bne :-
        lda #0
        sta $ff1f
        lda tm
        sta $ff06
        inc ln
        lda ln
        cmp #14
        bne frow
        ldx #14
:       cpx $ff1d
        bne :-
        lda #$7f                ; the only colours: one row for the whole picture
        sta $ff06
        lda #0
        sta $ff1f
        ldx #Y0-3
:       cpx $ff1d
        bne :-
        lda #0
        sta $ff1f
        lda #0
        sta $ff1b
        lda #0
        sta $ff1a
        WASTE 2
        SYNC BASE, LEAD
        lda #$38+((Y0+4)&7)
        sta $ff06
        ldx v12
        jmp k1
k1:     lda first               ; the first line: also the bitmap
        sta $ff1b
        lda v1a
        sta $ff1a
        clc
        lda D06+N
        sta $ff06
k61:    ldy C16T+N
k51:    lda C15T+N
        sty $ff16               ; not seen in the empty line above
        sta $ff15
        stx $ff12
        lda FF+N
        sta $ff07
        lda SS+N
        sta $ff1f
        ldx #N-1
        jmp kl
        .segment "P0"
kend:   WASTE 28
        lda #$6f                ; display off: a faster processor from here on
        sta $ff06
        lda fh
        ora #$38
        sta $ff12
        jsr play
        lda still
        beq :+
        jsr dim
        bne :++                 ; always
:       inc t
        jsr frame
:       STAMP
out:    LEAVE
late:   inc DBG+6
        lda $ff1d
        sta DBG+7
        jmp out
; ---------------------------------------------------------------- the next picture
        .segment "CODE"
frame:  ldy #5
:       lda (pt),y
        sta sl,y
        dey
        bpl :-
        tax                     ; the slope and the wrap's direction
        lsr
        lsr
        tay
        lsr
        lsr
        clc
        adc #1
        asl
        asl
        asl
        ora fh
        sta v12
        tya
        and #3
        sta v1a
        lda dd                  ; steps from line to line: the slope's least ones and a little more
        lsr
        lsr
        lsr
        lsr
        clc
        adc DXL,x
        .repeat 4, I
        sta .ident(.sprintf("dxl%d",I))+1
        .endrepeat
        lda DXH,x
        adc #0
        .repeat 4, I
        sta .ident(.sprintf("dxh%d",I))+1
        .endrepeat
        lda dd
        and #$0f
        asl
        asl
        adc DKL,x
        .repeat 4, I
        sta .ident(.sprintf("dkl%d",I))+1
        .endrepeat
        lda DKH,x
        adc #0
        .repeat 4, I
        sta .ident(.sprintf("dkh%d",I))+1
        .endrepeat
        ldx sl                  ; the slope's number
        txa
        lsr
        tax
        lda #0
        rol                     ; the direction
        pha
        txa
        and #1
        tay
        clc
        adc #>RO
        .repeat 4, I
        sta .ident(.sprintf("r%d",I))+2
        .endrepeat
        tya
        clc
        adc #>SU
        .repeat 4, I
        sta .ident(.sprintf("s%d",I))+2
        .endrepeat
        ldy PH,x
        iny
        .repeat 4, I
        sty .ident(.sprintf("c%d",I))+1
        .endrepeat
        pla
        beq @p
        lda PL,x
        sta wl
        lda PH,x
        sta wh
        lda JL,x
        sta jl
        lda JH,x
        jmp @q
@p:     sec                     ; the other way
        lda #0
        sbc PL,x
        sta wl
        lda #0
        sbc PH,x
        sta wh
        sec
        lda #0
        sbc JL,x
        sta jl
        lda #0
        sbc JH,x
@q:     sta jh
        ldx t                   ; the light
        lda LP,x
        sta k5+1
        sta k6+1
        clc
        adc #<N
        sta k51+1
        sta k61+1
        lda pt                  ; six bytes for each picture, in three places
        clc
        adc #6
        sta pt
        bcc :+
        inc pt+1
:       ldx seg
        cmp e_l,x
        bne @s
        lda pt+1
        cmp e_h,x
        bne @s
        inx
        cpx #3
        bne :+
        ldx #0
:       stx seg
        lda b_l,x
        sta pt
        lda b_h,x
        sta pt+1
@s:     ldx #N
        clc
        jmp lp
        WRAP 0
        WRAP 1
lp:     .repeat 4, I
        lda xl
        .ident(.sprintf("dxl%d",I)): adc #0
        sta xl
        lda xh
        .ident(.sprintf("dxh%d",I)): adc #0
        .ident(.sprintf("c%d",I)): cmp #0
        bcs .ident(.sprintf("w%d",I))
        sta xh
        .ident(.sprintf("b%d",I)): sta XX-I,x
        tay
        lda FN,y
        sta FF-I,x
        lda kl0
        .ident(.sprintf("dkl%d",I)): adc #0
        sta kl0
        lda kh
        .ident(.sprintf("dkh%d",I)): adc #0
        sta kh
        tay
        .ident(.sprintf("s%d",I)): lda SU,y
        sta SS-I,x
        clc
        .ident(.sprintf("r%d",I)): lda RO,y
        sta LL-I,x
        .endrepeat
        dex
        dex
        dex
        dex
lend:   cpx #64
        beq lhalf
        clc                     ; the comparison sets it
        jmp lp
        WRAP 2
        WRAP 3
lhalf:  lda #0
        cmp lend+1
        beq :+
        sta lend+1
        lda #$7f                ; display on again: after line 205, before line 0
        sta $ff06
        clc
        jmp lp
:       lda #64
        sta lend+1
        ldy XX+N
        lda CE,y
        clc
        adc LL+N
        sta first
        rts
        .segment "T8"
b_l:    .byte <S1,<S2,<S3
b_h:    .byte >S1,>S2,>S3
e_l:    .byte <S1E,<S2E,<S3E
e_h:    .byte >S1E,>S2E,>S3E
        .segment "P0"
; the light: a new step in every fourth picture, while the floor stands still
dim:    inc sc
        lda fade
        asl
        asl
        asl
        asl
        sta tm
        lda sc                  ; one table in two pictures, then the fixed colours, then a rest
        and #3
        lsr
        bne @c
        ror
        tax
@l:     lda C15O,x
        sec
        sbc tm
        bcs :+
        lda #0
:       sta C15T,x
        lda C16O,x
        sec
        sbc tm
        bcs :+
        lda #0
:       sta C16T,x
        inx
        txa
        and #$7f
        bne @l
        beq @r
@c:     bcs @r
        ldx #39                 ; dark $12, terracotta $42: brightness in the first map, 1 and 4
        lda #$42
        sec
        sbc tm
        bcs :+
        lda #0
:       and #$70
        sta tm
        lda fade
        bne :+
        inc tm
:       lda tm
        sta CMAP,x
        dex
        bpl :-
        lda fade
        clc
        adc fd
        cmp #9
        bcs :+
        sta fade
        bcc @r
:       lda #0
        sta still
@r:
:       lda $ff1d               ; display on again: after line 205, before line 0
        cmp #210
        bcc :-
        lda #$7f
        sta $ff06
        rts
; ---------------------------------------------------------------- called by the script; in the gap behind the resident part
        .segment "INIT"
enter:  ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        tax
@t:     txa                     ; tables that need not come from the disk
        lsr
        lsr
        lsr
        sta tm
        txa
        clc
        adc #7
        bcs :+
        lsr
        lsr
        lsr
        sta CE,x                ; its second half is overwritten below
:       stx tm
        lda #<(Y0+3+N)          ; index N is line 0
        sec
        sbc tm
        and #7
        ora #$38
        sta D06,x
        lda C15T,x
        sta C15O,x
        lda C16T,x
        sta C16O,x
        lda #0
        sta C15T,x
        sta C16T,x
        inx
        bne @t
        ldx #127
:       txa
        eor #7
        clc
        adc #1
        and #7
        ora #$10
        sta FN,x
        dex
        bpl :-
        ldx #0                  ; 20 stored lines: k * 20 / 256
        stx xl
        stx xh
@k:     ldy xh
        jsr @one
        sta SU,x
        lda tm
        sta RO,x
        tya
        clc
        adc #20
        tay
        jsr @one
        sta SU+256,x
        lda tm
        sta RO+256,x
        lda xl
        clc
        adc #20
        sta xl
        bcc :+
        inc xh
:       inx
        bne @k
        lda #$22                ; hues: both 2
        ldx #39
:       sta CMAPH,x
        dex
        bpl :-
        lda #<S1
        sta pt
        lda #>S1
        sta pt+1
        lda #8
        sta fade
        lda #$ff
        sta fd
        sta still
        lda #$38
        sta b12
        lda #0
        sta $ff19
        jsr waitgo
        sei
        lda #$18                ; four colours from the start: in the other mode empty is not black, and the line above the window would show
        sta $ff07
        jsr frame
        SETW $fffe, irq
        lda #5
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        cli
        lda #E_FLOOR-1          ; it stops and the light goes out in the last bar
:       cmp mbar
        bne :-
        lda #7
:       cmp mrow
        bne :-
        lda #0
        sta fade
        lda #1
        sta fd
        sta still
        lda #E_FLOOR
:       cmp mbar
        bne :-
        jmp black
@one:   lda #0                  ; Y: line; tm: 51 cells for every eight lines
        sta tm
        tya
        lsr
        lsr
        lsr
        beq :++
        sty wl
        tay
        lda #0
:       clc
        adc #51
        dey
        bne :-
        sta tm
        ldy wl
:       tya
        and #7
        rts
