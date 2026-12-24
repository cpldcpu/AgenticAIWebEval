; HAPPY SLOPMAS - Latent, C64 one-file demo 06. Somebody asks a machine for a Christmas picture.
        .setcpu "6502X"
        .export start
DEBUG   = $0340                 ; "DBG!", frames, late
frame   = DEBUG+4
late    = DEBUG+6
SCREEN  = $4000
CHARS   = $4800
BITMAP  = $6000
NOISE   = $3800                 ; four pages with a half, a quarter, an eighth, a sixteenth of the bits set, then zeros
LINE    = SCREEN+24*40          ; the lowest line of the talk
LINEC   = $d800+24*40
SNOWP   = $10                   ; sprite pictures at SCREEN+$400
TOPL    = 8                     ; first band of snow
        .zeropage
ptr:    .res 2
dst:    .res 2
scr:    .res 2
colr:   .res 2
np:     .res 2
sp:     .res 2                  ; script
rnd:    .res 2
t:      .res 2
gen:    .res 1                  ; picture that is generated
pass:   .res 1
left:   .res 2
quota:  .res 1
col:    .res 1
wait:   .res 1
busy:   .res 1
dance:  .res 1
dstate: .res 1
lampn:  .res 1
lampb:  .res 1
lampph: .res 1
clr:    .res 1
; display.inc
band:   .res 1
bandy:  .res 1
fall:   .res 1                  ; 0-41 lines, and whole bands
fallp:  .res 1
swayc:  .res 1
sky:    .res 1
pt:     .res 1
; music.inc
fx:     .res 1                  ; 1 key, 2 answer, 3-8 noise of the picture
fxt:    .res 1
mon:    .res 1
song:   .res 1
bar:    .res 1
slot:   .res 1
mtick:  .res 1
beat:   .res 1
full:   .res 1
nmel:   .res 1
mel:    .res 1
age:    .res 1
chord:  .res 1
nev:    .res 1                  ; bit 0 bass, bit 1 bells, bit 2 chord
mq:     .res 2
stab:   .res 1
arp:    .res 1

        .segment "BASIC"
        .word :+, 2026
        .byte $9e, "2061", 0
:       .word 0
        jmp start

        .code
start:  sei
        ldx #$ff
        txs
        lda #$35
        sta $01
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda #0
        sta $dc0e
        sta $dc0f
        sta $dd0e
        sta $dd0f
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d011
        sta $d020
        sta $d021
        sta $d015
        ldx #2
:       sta 0,x
        inx
        bne :-
        lda #$33                ; letters from the character ROM
        sta $01
:       .repeat 8, i
        lda $d000+i*$100,x
        sta CHARS+i*$100,x
        .endrepeat
        inx
        bne :-
        lda #$35
        sta $01
:       lda #0                  ; the picture is black: every dot has the colour of the colour RAM
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        sta SCREEN,x
        sta SCREEN+$100,x
        sta SCREEN+$200,x
        sta $0300,x
        inx
        bne :-
:       lda #$20                ; five rows of text
        sta SCREEN+$320,x
        inx
        cpx #200
        bne :-
        lda #<BITMAP
        sta ptr
        lda #>BITMAP
        sta ptr+1
        ldx #27                 ; also the row between picture and text
        ldy #0
        lda #$ff
:       sta (ptr),y
        iny
        bne :-
        inc ptr+1
        dex
        bne :-
        lda #$5a
        sta rnd
        sta rnd+1
:       jsr random
        sta NOISE,x
        jsr random
        and NOISE,x
        sta NOISE+$100,x
        jsr random
        and NOISE+$100,x
        sta NOISE+$200,x
        jsr random
        and NOISE+$200,x
        sta NOISE+$300,x
        lda #0
        sta NOISE+$400,x
        inx
        bne :-
        ldx #3
:       lda dbg,x
        sta DEBUG,x
        dex
        bpl :-
        ldx #7
:       lda #1
        sta $d027,x
        dex
        bpl :-
        lda #$ff
        sta $d017
        sta $d01d
        lda #0
        sta $d01c
        sta $d01b
        lda #3
        sta $dd02
        lda #2                  ; bank 1
        sta $dd00
        lda #<SCRIPT
        sta sp
        lda #>SCRIPT
        sta sp+1
        jsr musinit
        jsr display
; ---- the script
next:   jsr arg
        cmp #0
        beq stay
        cmp #1
        beq cwait
        cmp #2
        bne :+
        jmp cuser
:       cmp #3
        bne :+
        jmp cmach
:       cmp #4
        bne :+
        jsr arg
        jsr picture
        jmp next
:       cmp #5
        bne :+
        jsr arg
        jsr musplay
        jmp next
:       jsr arg
        sta dance
        jmp next
stay:   jsr tick
        jmp stay
cwait:  jsr arg
        sta wait
:       jsr tick
        dec wait
        bne :-
        jmp next
arg:    ldy #0
        lda (sp),y
skip:   inc sp
        bne :+
        inc sp+1
:       rts

; somebody types: a cursor, a click for every letter, and never quite evenly
cuser:  jsr scroll
        lda #13
        sta clr
        lda #'>'
        jsr put
        inc col
        lda #$20
        sta LINE+1
        jsr cursor
        ldx #16
        jsr ticks
cu1:    jsr arg
        cmp #$ff
        beq cu2
        pha
        jsr random
        and #3
        clc
        adc #2
        tax
        jsr ticks
        pla
        jsr put
        lda #1
        sta fx
        jmp cu1
cu2:    ldx #24
        bne ends
; the machine answers in pieces of a few letters, as such machines do
cmach:  jsr scroll
        lda #1
        sta clr
        jsr cursor
        ldx #14
        jsr ticks
cm1:    jsr random
        and #3
        sta t
cm2:    ldy #0
        lda (sp),y
        cmp #$ff
        beq cm3
        jsr put
        jsr skip
        dec t
        bpl cm2
        lda #2
        sta fx
        ldx #4
        jsr ticks
        jmp cm1
cm3:    jsr skip
        ldx #14
ends:   jsr ticks
        ldx col
        cpx #40
        bcs :+
        lda #$20                ; the cursor goes
        sta LINE,x
:       jmp next
put:    ldx col                 ; letter A, and the cursor behind it
        sta LINE,x
        lda clr
        sta LINEC,x
        inc col
cursor: ldx col
        cpx #40
        bcs :+
        lda clr
        sta LINEC,x
        lda #$a0
        sta LINE,x
:       rts
scroll: ldx #0                  ; two lines are enough: a question and its answer
        stx col
:       lda LINE,x
        sta LINE-80,x
        lda LINEC,x
        sta LINEC-80,x
        lda #$20
        sta LINE,x
        inx
        cpx #40
        bne :-
        rts

ticks:  txa
        pha
        jsr tick
        pla
        tax
        dex
        bne ticks
        rts
; ---- one frame: fairy lights, and the dance on every second beat
tick:   lda #0
        sta busy
        lda frame
:       cmp frame
        beq :-
        inc busy
        lda frame
        and #7
        bne tk3
        ldx lampn
        beq tk3
        inc lampph
        ldy lampb
tk1:    lda LPLL,y
        sta colr
        lda LPHI,y
        sta colr+1
        lda LID,y
        clc
        adc lampph
        and #7
        stx t+1
        tax
        lda LCOL,x
        ldx #0
        sta (colr,x)
        ldx t+1
        iny
        dex
        bne tk1
tk3:    lda dance
        beq tkx
        lda left
        bne tk5
        lda beat
        and #1
        cmp dstate
        beq tkx
        sta dstate
        eor #1
        clc
        adc #8
        jsr setpic
tk5:    lda #5                  ; without noise
        sta pass
        lda #20
        sta quota
tk6:    jsr cell
        jsr nextcell
        lda left
        beq tkx
        dec quota
        bne tk6
tkx:    rts
LCOL:   .byte 7,7,2,2,3,3,4,4

; ---- a picture out of noise. Every cell comes six times, each time with less noise; the first two times in the wrong colours
setpic: sta gen
        tax
        lda PBL,x
        sta ptr
        lda PBH,x
        sta ptr+1
        lda PCNL,x
        sta left
        lda PCNH,x
        sta left+1
        rts
picture:jsr setpic
        lda #6                  ; (at first there is no sky either)
        sta sky
        lda #0
        sta pass
        lda gen                 ; the lamps of the old tree go out
        cmp #4
        bne pi1
        lda #0
        sta lampn
pi1:    ldx gen
        lda PQU,x
        sta quota
pi2:    jsr cell
        jsr nextcell
        lda left
        ora left+1
        bne pi3
        lda gen
        jsr setpic
        inc pass
        lda pass
        cmp #6
        beq pi4
pi3:    dec quota
        bne pi2
        lda pass
        clc
        adc #3
        sta fx
        jsr tick
        jmp pi1
pi4:    lda #0
        sta left
        sta left+1
        lda gen
        sec
        sbc #3
        cmp #2
        bcs :+
        tax
        lda LAMPB,x
        sta lampb
        lda LAMPN,x
        sta lampn
:       rts
nextcell:                       ; steps through the list so that every cell is met once, in no visible order
        lda left
        bne :+
        dec left+1
:       dec left
        ldx gen
        lda ptr
        clc
        adc PSTL,x
        sta ptr
        lda ptr+1
        adc PSTH,x
        sta ptr+1
        lda ptr
        cmp PEL,x
        lda ptr+1
        sbc PEH,x
        bcc :+
        lda ptr
        sec
        sbc PNUL,x
        sta ptr
        lda ptr+1
        sbc PNUH,x
        sta ptr+1
:       rts
cell:   ldy #0
        lda (ptr),y
        sta scr
        sta colr
        sta dst
        iny
        lda (ptr),y
        sta t
        ora #>SCREEN
        sta scr+1
        lda t
        ora #$d8
        sta colr+1
        lda t
        asl dst
        rol
        asl dst
        rol
        asl dst
        rol
        ora #>BITMAP
        sta dst+1
        lda dst                 ; the source is four bytes further on
        sec
        sbc #4
        sta dst
        bcs :+
        dec dst+1
:       jsr random
        and #$7f
        sta np
        ldx pass
        lda NPAGE,x
        sta np+1
        cpx #2
        bcs :+
        lda rnd+1               ; wrong colours
        and #15
        tax
        lda DULL,x
        ldy #0
        sta (scr),y
        lda DULL+1,x
        sta (colr),y
        jmp ce1
:       iny
        lda (ptr),y
        ldy #0
        sta (scr),y
        ldy #3
        lda (ptr),y
        ldy #0
        sta (colr),y
ce1:    ldy #4
        .repeat 8
        lda (ptr),y
        eor (np),y
        sta (dst),y
        iny
        .endrepeat
        rts
NPAGE:  .byte >NOISE, >NOISE, >NOISE+1, >NOISE+2, >NOISE+3, >NOISE+4
DULL:   .byte $bc,$0b,$6b,$cf,$be,$e6,$fc,$0c,$4b,$b0,$ec,$6e,$cb,$2b,$b6,$f1,$0c
random: lda rnd
        lsr
        rol rnd+1
        bcc :+
        eor #$b4
:       sta rnd
        eor rnd+1
        rts
dbg:    .byte "DBG!"
        .include "display.inc"
        .include "music.inc"
        .include "gen.inc"
        .segment "CELLS"
CELLS:  .incbin "gen_cells.bin"
