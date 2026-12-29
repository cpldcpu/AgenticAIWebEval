; FLYBACK, part BOARD: a flight over the circuit board at 50 pictures per second. The ground is a picture in perspective whose bars take turns in three colours, in two
; phases; the components are sprites in eight sizes, placed by their distance, sorted by height and shared out to the eight sprites of the VIC (a multiplexer).
; run: from its bar of the music to the next part's
        .include "res.inc"
        .include "bars.inc"
        .export run
NOBJ    = 6
NV      = 24                            ; sprites on the screen
SCR0    = $c000
SCR1    = $c400
SPR     = ($d800 - $c000) / 64
HOR     = 138                           ; raster line of the horizon
LET     = 200                           ; the letters A to Z in the character sets
        .zeropage
zlo:    .res NOBJ                       ; distance, as an index into the tables
zhi:    .res NOBJ
kind:   .res NOBJ
lane:   .res NOBJ
bar:    .res 2
phase:  .res 1
nv:     .res 1
ob:     .res 1
px:     .res 2
py:     .res 1
en:     .res 1
enn:    .res 1
pcol:   .res 1
seq:    .res 1
last:   .res 1
ready:  .res 1
ii:     .res 1                          ; the interrupts' place in the list
nn:     .res 1
s1:     .res 1
s2:     .res 1
s3:     .res 1
d10:    .res 1
line_:  .res 1
fade:   .res 1
col3:   .res 3
order:  .res NV+1                       ; in the zero page for sty order+1,x
        .code
run:    jsr black
        jsr init
        sei
        lda #$35
        sta $01
        lda #<top
        sta $fffe
        lda #>top
        sta $ffff
        lda #<split
        sta $fffa
        lda #>split
        sta $fffb
        lda #20
        sta $d012
        lda #$1b
        sta $d011
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
main:   lda fr
:       cmp fr
        beq :-
        jsr move
        jsr build
        jsr sort
        jsr text
        lda row+1                       ; over?
        cmp #>(R_filament - 2)
        bcc main
        bne :+
        lda row
        cmp #<(R_filament - 2)
        bcc main
:       sei
        lda #$35
        sta $01
        lda #0
        sta $dd0e
        lda #$7f
        sta $dd0d
        lda $dd0d
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        jsr black
        cli
        rts
; ---- everything into its place
init:   sei
        lda #$35
        sta $01
        lda #0
        sta $dd00
        sta $d021
        sta $d020
        sta $d01b
        sta $d017
        sta $d01d
        lda #$ff
        sta $d01c
        lda #0
        sta $d025
        lda #15
        sta $d026
        lda #$d8
        sta $d016
        ldx #0
:       lda #15                         ; ground: the traces are yellow
        sta $d800+11*40,x
        sta $d800+11*40+$100,x
        sta $d800+11*40+$130,x
        lda #0
        sta $d800,x
        sta $d800+11*40-$100,x
        inx
        bne :-
        ldx #39
:       lda #6+8
        sta $d800+6*40,x
        lda #4+8
        sta $d800+7*40,x
        lda #2+8
        sta $d800+8*40,x
        sta $d800+9*40,x
        lda #7+8
        sta $d800+10*40,x
        dex
        bpl :-
        lda #$34
        sta $01
        ldx #0                          ; the sky: an empty character, and lines that get denser towards the horizon
        lda #255
:       sta SCR0,x
        sta SCR1,x
        sta SCR0+11*40-$100,x
        sta SCR1+11*40-$100,x
        inx
        bne :-
        ldy #4
@r:     ldx skyl,y
        stx @a+1
        stx @b+1
        ldx skyh,y
        stx @a+2
        inx
        inx
        inx
        inx
        stx @b+2
        tya
        clc
        adc #250
        ldx #39
@a:     sta SCR0,x
@b:     sta SCR1,x
        dex
        bpl @a
        dey
        bpl @r
        ldx #39                         ; the skyline: whole characters stay black
@h:     ldy skyline,x
        beq @n
@v:     lda skyrl-1,y                   ; from the horizon up
        sta @c+1
        sta @d+1
        lda skyrh-1,y
        sta @c+2
        clc
        adc #4
        sta @d+2
        lda #255
@c:     sta SCR0,x
@d:     sta SCR1,x
        dey
        bne @v
@n:     dex
        bpl @h
        ldx #39
:       lda sky,x
        sta $c800+250*8,x
        sta $d000+250*8,x
        dex
        bpl :-
        ldx #7
        lda #0
:       sta $c800+255*8,x
        sta $d000+255*8,x
        dex
        bpl :-
        lda #$31                        ; letters from the machine's own font
        sta $01
        ldx #0
:       lda $d008,x
        sta letters,x
        inx
        cpx #26*8
        bne :-
        lda #$34
        sta $01
        ldx #0
:       lda letters,x
        sta $c800+LET*8,x
        sta $d000+LET*8,x
        inx
        cpx #26*8
        bne :-
        ldx #NOBJ-1
:       lda zinit,x
        sta zhi,x
        lda #0
        sta zlo,x
        txa
        tay
        lda kinds,y
        sta kind,x
        lda lanes,y
        sta lane,x
        dex
        bpl :-
        lda #NOBJ
        sta seq
        ldx #NV-1
:       txa
        sta order,x
        lda #255
        sta vy,x
        sta ly,x
        dex
        bpl :-
        lda #0
        sta bar
        sta bar+1
        sta phase
        sta ready
        sta nn
        sta fade
        sta tline
        lda #255
        sta tnow
        cli
        rts
skyl:   .repeat 5, I
        .byte <(SCR0 + (6 + I) * 40)
        .endrepeat
skyh:   .repeat 5, I
        .byte >(SCR0 + (6 + I) * 40)
        .endrepeat
skyrl:  .repeat 5, I
        .byte <(SCR0 + (10 - I) * 40)
        .endrepeat
skyrh:  .repeat 5, I
        .byte >(SCR0 + (10 - I) * 40)
        .endrepeat
sky:    .byte 0,0,0,0,$ff,0,0,0,  $ff,0,0,0,$ff,0,0,$ff,  0,$ff,0,$ff,0,$ff,0,$ff,  $ff,0,$ff,$ff,$ff,$ff,$ff,$ff,  $ff,0,$ff,0,$ff,$ff,$ff,$ff
letters:.res 26*8
; the skyline: height of the black in front of the light, in rows, for each column
skyline:.byte 3,3,3,1,4,4,1,2,2,2,0,3,3,1,1,2,0,1,0,0,0,0,1,0,2,2,1,0,3,1,3,0,2,2,4,4,4,1,3,3
; ---- objects come closer; the nearest one goes round to the horizon
move:   ldx #NOBJ-1
@o:     ldy zhi,x
        lda zlo,x
        clc
        adc steplo,y
        sta zlo,x
        lda zhi,x
        adc stephi,y
        bcs @new
        sta zhi,x
        dex
        bpl @o
        jmp @bars
@new:   lda #0
        sta zhi,x
        ldy seq
        inc seq
        tya
        and #31
        tay
        lda kinds,y
        sta kind,x
        lda lanes,y
        sta lane,x
        dex
        bpl @o
@bars:  lda bar
        clc
        adc #<BARSTEP
        sta bar
        bcc :+
        inc phase
        lda phase
        cmp #6
        bcc :+
        lda #0
        sta phase
:       rts
; ---- all sprites of all objects
build:  lda #0
        sta nv
        ldx #NOBJ-1
@o:     stx ob
        ldy zhi,x
        lda ytab,y
        sta py
        lda lane,x                      ; 0: middle, 1 to 3: right, 129 to 131: left
        and #$7f
        clc
        adc #>lane0
        sta @l+2
@l:     lda lane0,y
        sta px
        lda lane,x
        bmi @left
        lda px
        clc
        adc #184
        sta px
        lda #0
        rol
        sta px+1
        jmp @x
@left:  lda #184
        sec
        sbc px
        sta px
        lda #0
        sbc #0
        sta px+1
@x:     lda kind,x
        tay
        lda bd_col,y
        sta pcol
        tya
        asl
        asl
        asl
        ldy zhi,x
        clc
        adc size,y
        tax
        lda bd_count,x
        sta enn
        lda bd_first,x
        tay
        ldx nv
@e:     lda py
        clc
        adc bd_dy,y                     ; dy is negative
        bcc @no                         ; above the screen
        cmp #250
        bcs @no
        cmp #40
        bcc @no
        sta vy,x
        lda bd_dx,y
        bmi @neg
        clc
        adc px
        sta vx,x
        lda px+1
        adc #0
        jmp @hi
@neg:   clc
        adc px
        sta vx,x
        lda px+1
        adc #$ff
@hi:    bmi @no
        beq @in
        cmp #2
        bcs @no
        pha
        lda vx,x
        cmp #<345
        pla
        bcs @no
@in:    sta vh,x
        lda bd_ptr,y
        clc
        adc #SPR
        sta vp,x
        lda pcol
        sta vc,x
        inx
        cpx #NV
        beq @full
@no:    iny
        dec enn
        bne @e
        stx nv
        ldx ob
        dex
        bmi :+
        jmp @o
@full:  stx nv
:       ldx nv
        lda #255
:       cpx #NV
        bcs :+
        sta vy,x
        inx
        bne :-
:       rts
; ---- order by height, then a list for the interrupts
sort:   ldx #0
@s:     ldy order+1,x
        lda vy,y
        ldy order,x
        cmp vy,y
        bcs @ok
        stx s3                          ; swap and go back
@back:  lda order+1,x
        ldy order,x
        sta order,x
        sty order+1,x
        dex
        bmi @res
        ldy order+1,x
        lda vy,y
        ldy order,x
        cmp vy,y
        bcc @back
@res:   ldx s3
@ok:    inx
        cpx #NV-1
        bne @s
listw: lda ready                       ; the old list is in use until the last line of the picture
        bne listw
        ldx #NV-1
@c:     ldy order,x
        lda vy,y
        sta ly,x
        lda vx,y
        sta lx,x
        lda vh,y
        sta lh,x
        lda vp,y
        sta lp,x
        lda vc,y
        sta lc,x
        dex
        bpl @c
        rts
; ---- a line of text in the sky for two bars
text:   lda row                         ; which one? 64 rows each
        sec
        sbc #<R_board
        sta s3
        lda row+1
        sbc #>R_board
        asl s3
        rol
        asl s3
        rol
        cmp tnow
        beq @old
        sta tnow
        cmp #5
        bcs @none
        ldx #0
        stx tline
        asl
        asl
        asl
        sta s3
        asl
        asl
        clc
        adc s3
        sta @src+1
        lda #>texts
        adc #0
        sta @src+2
        lda @src+1
        clc
        adc #<texts
        sta @src+1
        bcc :+
        inc @src+2
:       ldx #39
@src:   lda texts,x
        sta SCR0+80,x
        sta SCR1+80,x
        dex
        bpl @src
@none:  rts
@old:   lda tline
        cmp #255
        beq @none
        inc tline
        rts
tnow:   .byte 255
tline:  .byte 0
tramp:  .byte 0,6,6,4,4,5,3,7,1
; ---- interrupts: the first eight sprites, then one after the other as soon as a sprite is free
top:    pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        lda #<((138-20)*63-60)          ; the horizon comes from the other CIA, so that the sprites cannot delay it
        sta $dd04
        lda #>((138-20)*63-60)
        sta $dd05
        lda #$81
        sta $dd0d
        lda #$19
        sta $dd0e
        lda #0
        sta $d021
        lda phase
        lsr
        tax
        lda #$02                        ; screen $C000, characters $C800
        bcc :+
        lda #$14                        ; screen $C400, characters $D000
:       sta $d018
        lda turn,x
        sta col3
        lda turn+1,x
        sta col3+1
        lda turn+2,x
        sta col3+2
        ldx #7
        lda #0
        sta d10
@p:     txa
        asl
        tay
        lda ly,x
        sta $d001,y
        lda lx,x
        sta $d000,y
        lda lc,x
        sta $d027,x
        lda lp,x
        sta SCR0+$3f8,x
        sta SCR1+$3f8,x
        lda lh,x
        lsr
        rol d10
        dex
        bpl @p
        lda d10
        sta $d010
        lda #$ff
        sta $d015
        ldx #8
        stx ii
        jsr next
        inc ready                       ; the list is in use now
        jsr mplay                       ; music while there is time, the counters for the main program
        lda tline                       ; the text's colour
        lsr
        lsr
        cmp #8
        bcc :+
        lda #8
        ldx tline
        cpx #140
        bcc :+
        txa
        sbc #140
        lsr
        lsr
        eor #$ff
        clc
        adc #9
        bpl :+
        lda #0
:       tax
        lda tramp,x
        ldx #39
:       sta $d800+80,x
        dex
        bpl :-
        jmp irqout
next:   ldx ii                          ; when can sprite ii be set? 21 lines after sprite ii - 8 began
        cpx #NV
        bcs @end
        lda ly,x
        cmp #255
        beq @end
        lda ly-8,x                      ; in its last line the old one can go
        clc
        adc #20
        sta $d012
        cmp $d012
        bcc @now                        ; already over
        sbc #1
        cmp $d012
        bcc @now
        lda #<multi
        sta $fffe
        lda #>multi
        sta $ffff
        rts
@now:   lda #1                          ; the line just set may be this one: forget its request, or the next sprite comes too early
        sta $d019
        ldx ii
        jsr one
        jmp next
@end:   lda #<bottom
        sta $fffe
        lda #>bottom
        sta $ffff
        lda #251
        sta $d012
        rts
one:    txa
        and #7
        asl
        tay
        lda ly,x
        sta $d001,y
        txa
        and #7
        tay
        lda lp,x
        sta SCR0+$3f8,y
        sta SCR1+$3f8,y
        lda lc,x
        sta $d027,y
        lda lh,x
        lsr
        lda $d010
        and clr,y
        bcc :+
        ora bit_,y
:       sta $d010
        tya
        asl
        tay
        lda lx,x
        sta $d000,y
        inc ii
        rts
multi:  pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        ldx ii
        jsr one
        jsr next
        jmp irqout
bottom: pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        lda #<top
        sta $fffe
        lda #>top
        sta $ffff
        lda #20
        sta $d012
        lda #0
        sta ready
        jmp irqout
split:  pha                             ; NMI: the board begins
        lda $01
        pha
        lda #$35
        sta $01
        lda $dd0d
        lda col3
        sta $d021
        lda col3+1
        sta $d022
        lda col3+2
        sta $d023
        pla
        sta $01
        pla
        rti
turn:   .byte 6,6,11,6,6                ; the bars' colours
clr:    .byte $fe,$fd,$fb,$f7,$ef,$df,$bf,$7f
bit_:   .byte 1,2,4,8,16,32,64,128
zinit:  .byte 0, 23, 50, 82, 124, 184
; the components in the order in which they come: kind (0 capacitor, 1 chip, 2 crystal, 3 resistor, 4 small capacitor) and lane
kinds:  .byte 0,1,3,0,2,4,1,0, 3,0,1,4,0,2,3,1, 0,4,1,0,3,2,0,1, 4,0,3,1,2,0,1,3
lanes:  .byte 3,130,2,131,1,129,2,130, 131,3,129,2,131,130,1,131, 2,130,3,129,130,3,131,1, 2,131,130,2,129,3,130,3
vy:     .res NV
vx:     .res NV
vh:     .res NV
vp:     .res NV
vc:     .res NV
ly:     .res NV+1
lx:     .res NV
lh:     .res NV
lp:     .res NV
lc:     .res NV
        .macro TX s                     ; 40 characters
        .repeat 40, I
        .if .strat(s, I) = 32
        .byte 255
        .else
        .byte .strat(s, I) - 65 + LET
        .endif
        .endrepeat
        .endmacro
texts:  TX "    EVERY PICTURE BEGINS IN A CHIP      "
        TX "    SIXTY THREE CYCLES FOR A LINE       "
        TX "  THREE HUNDRED AND TWELVE LINES A TIME "
        TX "         FIFTY TIMES A SECOND           "
        TX "      NOW FOLLOW ME INTO THE TUBE       "
        .include "bd.inc"
        .segment "TAB"
ytab:   .incbin "bd_y.bin"
size:   .incbin "bd_size.bin"
steplo: .incbin "bd_step_lo.bin"
stephi: .incbin "bd_step_hi.bin"
lane0:  .incbin "bd_l0.bin"
        .incbin "bd_l1.bin"
        .incbin "bd_l2.bin"
        .incbin "bd_l3.bin"
        .segment "VIC"
        .res 11*40, 255
        .incbin "bd_scr0.bin"
        .res $400 - 25*40
        .res 11*40, 255
        .incbin "bd_scr1.bin"
        .res $400 - 25*40
        .incbin "bd_ch0.bin"
        .incbin "bd_ch1.bin"
        .incbin "bd_spr.bin"
