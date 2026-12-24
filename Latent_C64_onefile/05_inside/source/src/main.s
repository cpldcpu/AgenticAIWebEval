; INSIDE - Latent, C64 one-file demo 05. A textured house that is bigger inside than outside.
        .setcpu "6502X"
        .export start
DEBUG   = $0340                 ; "DBG!", frames, late, pictures, slowest picture
frame   = DEBUG+4
late    = DEBUG+6
pics    = DEBUG+8
slow    = DEBUG+10
hist    = DEBUG+12              ; pictures that took 1, 2, 3, 4+ frames
SHOWN   = $0370                 ; for the check: position of the picture in buffer 0 and 1
LR      = $0200                 ; what the 34 rays found
UR      = $0222
VR      = $0244
NR      = $0266
BA      = $0290                 ; two columns of a texture
BB      = $02B0
old0    = $02D0                 ; height of the wall in each column of the two buffers
old1    = old0+34
FIGEL   = $0318                 ; the code of the figure
FIGEH   = $0320
mbar    = $0330                 ; music, for each voice: bar, triplet, delay, triplets left, next note, note, transposition, instrument
mslot   = mbar+3
mdel    = mbar+6
mleft   = mbar+9
mnew    = mbar+12
mnote   = $0360
mfresh  = mnote+3
mtr     = mnote+6
mins    = mnote+9
COLX    = $0380                 ; raster colours: the first of eight lines, the other seven
COLY    = COLX+26
SCR     = $C000
SPR     = $F800
TEX     = $1000                 ; 3 textures x 4 depths of fog x 64 half columns x 32
PER     = 504-1                 ; eight lines
FIRSTN  = 2196                  ; first interrupt below the picture
FIRSTB  = 9325                  ; and the one above it
DELAY1  = 75                    ; phase of the row interrupts
DELAY2  = 2
SLIDE   = 21                    ; the CIA of the C64C is one cycle earlier than the old one: room for both
.import __ZIRQ_LOAD__, __ZIRQ_RUN__, __MUSIC_LOAD__, __MUSIC_RUN__

        .include "zp.inc"
        .zeropage
.assert tp = $02, error, "tp"
px:     .res 2
py:     .res 2
pa:     .res 2
buf:    .res 1
ready:  .res 1
since:  .res 1
row:    .res 1
start0: .res 1
gx:     .res 2                  ; [0] heading west: 255 - px, [1] heading east: px
gy:     .res 2                  ; [0] north, [1] south
dxh:    .res 2
dyh:    .res 2
lsx:    .res 2
lsy:    .res 2
qx1l:   .res 4                  ; pointers into the tables of squares: [0] west, [2] east
qx1h:   .res 4
qx2l:   .res 4
qx2h:   .res 4
qy1l:   .res 4                  ; [0] north, [2] south
qy1h:   .res 4
qy2l:   .res 4
qy2h:   .res 4
        .exportzp tp

; ---- in the zero page: every 8 lines. In the middle of a text row the VIC is made to read a second screen.
; The badline starts on cycle 15, one cycle too late to restart the row: the three characters it misses are black.
; On the way the raster colour of ceiling and floor changes twice
        .segment "ZIRQ"
irq:    pha
        lda $dc04               ; how late are we?
        eor #$ff
        sta irqb+1
irqb:   bpl irqb                ; the later, the further into the slide
; variables of the ray caster fill the gap that the branch jumps over
t:      .res 1
u:      .res 1
v:      .res 1
l:      .res 1
h:      .res 1
tl:     .res 1
th:     .res 1
kl:     .res 1
frac:   .res 1
cnt:    .res 1
org:    .res 1
jx:     .res 1
side:   .res 1
col:    .res 1
n1:     .res 1
        .res SLIDE-(*-(irqb+2))
        .byte $c9,$c9,$c9,$c9,$c9,$c9,$c9,$c9,$c5,$ea
        stx irqx+1
opB:    lda #$14                ; second screen of this row
        sta $d018
        ldx row
        lda COLX,x
        sta $d021
        lda #$1f
        sta $d011               ; badline now
        lda COLY,x
        sta $d021
opA:    lda #$04
        sta $d018
        lda #$1b
        sta $d011
        inc row
        lda $dc0d
irqx:   ldx #0
        pla
        rti
.export opA, opB
ZIRQLEN = *-irq

        .segment "BASIC"
        .word :+, 2026
        .byte $9e, "2061", 0
:       .word 0
        jmp start

; everything up to the first picture lies where the textures will be
        .segment "INIT"
start:  sei
        ldx #$ff
        txs
        lda #$35
        sta $01
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda #0                  ; the timers of the KERNAL run on otherwise and leave an interrupt behind
        sta $dc0e
        sta $dc0f
        sta $dd0e
        sta $dd0f
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d011
        sta $d01a
        sta $d020
        sta $d021
        sta $d022               ; the walls' black
        sta $d023
        ldx #2
:       sta $00,x
        inx
        bne :-
        ldx #ZIRQLEN
:       lda __ZIRQ_LOAD__-1,x
        sta <__ZIRQ_RUN__-1,x
        dex
        bne :-
        ldx #0
:       lda #$ff
        .repeat 16, i
        sta SCR+i*$100,x
        .endrepeat
        lda #8
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        lda #0
        sta $0200,x
        sta $0300,x
        sta SPR,x
        sta SPR+$100,x
        inx
        bne :-
        ldx #3
:       lda dbg,x
        sta DEBUG,x
        dex
        bpl :-
        lda #3
        sta $dd02
        lda #0
        sta $dd00               ; bank 3
        lda #$18
        sta $d016
        ldx #33                 ; the columns start as full height: everything is drawn at first
        lda #25
:       sta old0,x
        sta old1,x
        dex
        bpl :-
        ldx #7                  ; eight sprites below the picture: 24 letters
:       txa
        clc
        adc #(SPR-SCR)/64
        sta SCR+$3f8,x
        sta SCR+$7f8,x
        sta SCR+$bf8,x
        sta SCR+$ff8,x
        txa
        asl
        tay
        lda sprx,x
        sta $d000,y
        lda #254
        sta $d001,y
        lda #0
        sta $d027,x
        dex
        bpl :-
        lda #$80
        sta $d010
        lda #0
        sta $d017
        sta $d01c
        sta $d01d
        lda #$ff
        sta $d015
        sta tnow
        sta twant
        sta texnow
        sta texnow+1
        sta texnow+2
        lda #7
        sta dim
        sta dimgoal
        lda #$ff
        sta palnow
        sta msec
        sta mcur
        ldx #0                  ; the music lives below $0800
:       lda __MUSIC_LOAD__,x
        sta __MUSIC_RUN__,x
        lda __MUSIC_LOAD__+$100,x
        sta __MUSIC_RUN__+$100,x
        lda __MUSIC_LOAD__+$200,x
        sta __MUSIC_RUN__+$200,x
        lda __MUSIC_LOAD__+$300,x
        sta __MUSIC_RUN__+$300,x
        inx
        bne :-
        ldx #24
        lda #0
:       sta $d400,x
        dex
        bpl :-
        lda #$46                ; voices 2 and 3 through the filter
        sta $d417
        lda #15
        sta volgoal
        lda #60
        sta cutoff
        jsr sync
        cli
        jmp run
        .segment "CODE"
run:    jsr storyinit
; ---- one picture after the other
main:   jsr advance
        lda buf                 ; for the check: which position this buffer shows
        asl
        asl
        asl
        tay
        ldx #0
:       lda px,x
        sta SHOWN,y
        iny
        inx
        cpx #6
        bne :-
        jsr render
        lda figure
        beq :+
        jsr drawfig
:       lda #1
        sta ready
:       lda ready               ; shown by the interrupt below the picture
        bne :-
        jsr palette
        lda buf
        eor #1
        sta buf
        jmp main
        .segment "INIT"
dbg:    .byte "DBG!"
sprx:   .byte 88, 112, 136, 160, 184, 208, 232, 0

; ---- cycle-exact start of the timers: CIA 1 fires every 8 lines, CIA 2 below and above the picture
sync:   lda #<PER
        sta $dc04
        lda #>PER
        sta $dc05
        lda #<FIRSTN
        sta $dd04
        lda #>FIRSTN
        sta $dd05
        lda #<FIRSTB
        sta $dd06
        lda #>FIRSTB
        sta $dd07
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        ldx #200                ; the screen is off, so there are no badlines
        jmp sync2
        .segment "SYNC"
sync2:  cpx $d012
        bne sync2               ; seen 0 to 6 cycles late
        .repeat 8               ; look again 62 cycles later, one cycle earlier in the line, until the look comes one cycle too early
        bit $02
        inx
        ldy #10
:       dey
        bne :-
        cpx $d012
        bne *+2                 ; too early: this round takes 63 cycles, it stays there
        .endrepeat
        lda #$11
        ldy #DELAY1
:       dey
        bne :-
        .res DELAY2, $ea
        bit $02
        sta $dc0e
        sta $dd0e
        sta $dd0f
        lda #<(19656-1)         ; from the second time on: one frame
        sta $dd04
        lda #>(19656-1)
        sta $dd05
        lda #<(19656-1)
        sta $dd06
        lda #>(19656-1)
        sta $dd07
        lda #$1b
        sta $d011
        lda #$81
        sta $dc0d
        lda #$83
        sta $dd0d
        rts
.assert >sync2 = >*, error, "sync2 crosses a page"

        .segment "CODE"
nmi:    pha
        lda $01
        pha
        lda #$35
        sta $01
        lda $dd0d
        lsr
        bcs below
        lda COLY                ; one line above the picture: the row interrupts may come again
        sta $d021
        lda #1
        sta row
        lda loading             ; (not while a room is built in the dark)
        bne :+
        lda $dc0d
        lda #$81
        sta $dc0d
:       pla
        sta $01
        pla
        rti
; ---- once per frame, in the last lines of the picture
below:  lda #$13                ; the lower border does not begin
        sta $d011
        txa
        pha
        tya
        pha
        lda #$01                ; no row interrupts until the next picture begins
        sta $dc0d
        lda #249
:       cmp $d012
        bcs :-
        ldx #8                  ; at the end of the last line: black
:       dex
        bne :-
        stx $d021
        inc frame
        bne :+
        inc frame+1
:       inc since
        lda ready
        beq nmix
        lda since
        cmp #2                  ; never faster than 25 pictures per second
        bcc nmix
        cmp slow
        bcc :+
        sta slow
:       cmp #5
        bcc :+
        lda #4
:       asl
        tax
        inc hist-2,x
        bne :+
        inc hist-1,x
:       inc pics
        bne :+
        inc pics+1
:       lda buf
        lsr
        lda #$04
        ldx #$14
        bcc :+
        lda #$24
        ldx #$34
:       sta opA+1
        stx opB+1
        sta $d018
        lda #0
        sta ready
        sta since
nmix:   lda #251
:       cmp $d012
        bcs :-
        lda #$1b
        sta $d011
        jsr texts
        jsr music
        pla
        tay
        pla
        tax
        pla
        sta $01
        pla
        rti

        .segment "MORE"
        .include "story.inc"
        .include "load.inc"
        .include "text.inc"
        .include "figure.inc"
        .include "render.inc"
        .include "music.inc"
        .segment "SCALERS"
        .incbin "gen_scale.bin"
        .segment "CHARS"
        .incbin "gen_chars.bin"
        .segment "SQUARES"
Q1:     .incbin "gen_sq.bin"
Q1L = Q1
Q1H = Q1+$200
Q2L = Q1+$400
Q2H = Q1+$600
        .include "gen.inc"
        .segment "PICTURES"     ; under the I/O
PICS:   .incbin "gen_pics.bin", 0, $800
        .segment "PICTURE2"
PICS2:  .incbin "gen_pics.bin", $800, $400
        .segment "PICTURE3"
PICS3:  .incbin "gen_pics.bin", $c00, $200
