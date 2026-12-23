; 38911 - Latent, C64 one-file demo 03. A machine remembers a town, and then it forgets it.
; Everything that can be seen is made again and again from the bytes in $0801-$9FFF. What is erased there is gone from the picture.
; One interrupt per frame, at the split below the town; the main loop draws the hidden picture and looks through the memory.
        .export start
        .import musicinit, musicplay, voiceset
frame   = $0344
overrun = $0346                 ; the camera had to wait for the picture
endline = $0348
late    = $034a                 ; the interrupt took longer than a frame
pass    = $034c                 ; pictures drawn
SPLIT   = 218
LETTERS = $e000
TEXT    = $cc00
CBUF    = $e800
ZEROS   = $ec00                 ; what a hole in the map shows
BANKTOWN= %10
BANKTEXT= %00
STRIP   = $c0                   ; characters of the memory strip
ROWS    = 21

        .zeropage
src:    .res 2                  ; main loop
dst:    .res 2
row:    .res 1
dcol:   .res 1
off:    .res 2
rnd:    .res 2
sp:     .res 2                  ; scanner
spage:  .res 1
smask:  .res 1
scp:    .res 2
acc:    .res 8
cnt:    .res 2
num:    .res 2
digit:  .res 1
seen:   .res 1
seen2:  .res 1
front:  .res 1                  ; shared
fcol:   .res 1
rcol:   .res 1
ready:  .res 1
look:   .res 1                  ; the next picture: 0 the same column, 1 one to the right, $ff one to the left
cam:    .res 2                  ; interrupt
camdir: .res 1
cami:   .res 1
evp:    .res 2                  ; forgetting
epause: .res 1
tfrac:  .res 1
tlo:    .res 1
thi:    .res 1
trnd:   .res 2
mfrac:  .res 1
mlo:    .res 1
mhi:    .res 1
mrnd:   .res 2
swp:    .res 1
fp:     .res 2
fn:     .res 1
flip:   .res 1
ip:     .res 2
iq:     .res 2
msb:    .res 1
swi:    .res 1
sayi:   .res 1
sayp:   .res 2
sayx:   .res 1
sayon:  .res 1
t0:     .res 1
t1:     .res 1

        .segment "BASIC"
        .word next, 10
        .byte $9e, "49152", 0
next:   .word 0
        .segment "TOWN"
        .incbin "gen_low.bin"
        .segment "EMPTY"
        .res $4000, 0
        .segment "TOWN2"
        .incbin "gen_high.bin"

        .segment "START"
start:  sei
        ldx #$ff
        txs
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d011
        sta $d020
        sta $d021
        sta $d015
        lda #$33                ; character ROM: the letters of the machine this runs on
        sta $01
        ldx #0
:       .repeat 8, i
        lda $d000+i*256,x
        sta LETTERS+i*256,x
        .endrepeat
        inx
        bne :-
        lda #$35
        sta $01
        lda #0
        ldx #src
:       sta $00,x
        inx
        bne :-
        tax
:       sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $daf0,x
        inx
        bne :-
        tax
:       sta ZEROS,x
        sta ZEROS+$100,x
        inx
        bne :-
        lda #32
:       sta TEXT+$300,x
        inx
        bne :-
        lda #0
:       sta LETTERS+STRIP*8,x   ; the strip is empty until the memory has been looked at
        sta LETTERS+STRIP*8+48,x
        inx
        bne :-
        ldx #15
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        ldx #37                 ; colours of the lower rows
:       txa
        ora #STRIP
        sta TEXT+22*40+1,x
        lda stripcol,x
        sta $d800+22*40+1,x
        lda #1
        sta $d800+21*40+1,x
        lda #14
        sta $d800+23*40+1,x
        dex
        bpl :-
        ldx #15
:       lda free,x
        sta TEXT+23*40+15,x
        dex
        bpl :-
        ldx #7
:       lda patno,x
        sta $5ff8,x
        sta $7ff8,x
        dex
        bpl :-
        lda #$ff
        sta $d01c
        lda #0
        sta $d017
        sta $d01d
        sta $d01b
        sta $d025
        lda #10
        sta $d026
        jsr musicinit
        lda #8
        sta spage
        lda #<forgets
        sta evp
        lda #>forgets
        sta evp+1
        lda #<TSEED
        sta trnd
        lda #>TSEED
        sta trnd+1
        lda #<MSEED
        sta mrnd
        lda #>MSEED
        sta mrnd+1
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #SPLIT-2
        sta $d012
        lda #$1b
        sta $d011
        lda #1
        sta $d01a
        asl $d019
        cli
        jmp remember
dbg:    .byte "DBG!",0,0,0,0,0,0,0,0,0,0,0,0
free:   .byte 2,1,19,9,3,32,2,25,20,5,19,32,6,18,5,5
patno:  .byte $69,$6a,$6b,$6c,$6d,$6e,$6f,$7e
nmi:    rti

        .code
; ---- one 4 x 8 cell: source in src, target in dst
        .macro COPY8
        ldy #7
        .repeat 7
        lda (src),y
        sta (dst),y
        dey
        .endrepeat
        lda (src),y
        sta (dst),y
        .endmacro

; the town comes back to mind, one cell after the other, in a random order
remember:
        lda #1
        sta rnd
        lda #0
        sta rnd+1
        sta row
        sta dcol
        jsr cell                ; the generator never gives 0
rloop:  lda frame+1
        bne :+
        lda frame
        cmp #30
        bcc rloop
:       .repeat 5
        jsr scan
        .endrepeat
        lda frame
        cmp seen2
        beq rloop
        sta seen2
        ldx #14
rstep:  lsr rnd+1               ; 11 bits, all 2047 values
        ror rnd
        bcc :+
        lda rnd+1
        eor #$05
        sta rnd+1
:       lda rnd
        and #$3f
        cmp #40
        bcs rskip
        sta dcol
        lda rnd+1
        sta row
        lda rnd
        asl
        rol row
        asl
        rol row
        lda row
        cmp #ROWS
        bcs rskip
        txa
        pha
        jsr cell
        pla
        tax
rskip:  lda rnd
        cmp #1
        bne :+
        lda rnd+1
        beq main
:       dex
        bne rstep
        beq rloop

cell:   ldx row
        jsr setrow
        ldx dcol
        jsr l1c
        rts

; ---- the main loop: the hidden picture, again and again
main:   lda ready
        beq :+
        jsr scan
        jmp main
:       lda fcol
        clc
        adc look
        cmp #CAMEND/8+1
        bcc :+
        lda fcol
:       sta dcol
        lda #0
        sta row
mrow:   jsr drawrow
        jsr scan
        lda look
        bne :+
        jsr scan
        jsr scan
:
        inc row
        lda row
        cmp #ROWS
        bne mrow
        lda dcol
        sta rcol
        inc pass
        bne :+
        inc pass+1
:       lda #1
        sta ready
        bne main

drawrow:ldx row
        lda maplo,x             ; where this row begins in the three maps
        clc
        adc dcol
        sta off
        lda maphi,x
        adc #0
        sta off+1
        lda off
        sta l1+1
        clc
        adc #<3360
        sta l2+1
        lda off+1
        sta l1+2
        adc #>3360
        sta l2+2
        lda l2+1
        clc
        adc #<3360
        sta l3+1
        lda l2+2
        adc #>3360
        sta l3+2
        lda rowslo,x
        sta s1+1
        sta s2+1
        lda rowshi,x
        tay
        clc
        adc #>CBUF
        sta s2+2
        tya
        clc
        adc #$7c
        ldy front
        beq :+
        sec
        sbc #$20
:       sta s1+2
        lda rowblo,x
        sta dst
        lda rowbhi,x
        clc
        adc #$60
        ldy front
        beq :+
        sec
        sbc #$20
:       sta dst+1
        ldx #0
cloop:
l1:     lda $ffff,x
        sta src
l2:     lda $ffff,x
        beq hole
notgone:sta src+1
l3:     ldy $ffff,x
        lda sets,y
s1:     sta $ffff,x
        lda sets+256,y
s2:     sta $ffff,x
        COPY8
        lda dst
        clc
        adc #8
        sta dst
        bcc :+
        inc dst+1
:       inx
        cpx #40
        bne cloop
        rts
hole:   lda #>ZEROS             ; nothing is known about this place any more
        bne notgone

; one cell of the first picture, straight to the screen. Used only while the town appears; x = column afterwards
setrow: lda maplo,x
        clc
        adc dcol
        sta off
        lda maphi,x
        adc #0
        sta off+1
        rts
l1c:    ldy #0
        lda (off),y
        sta src
        jsr nextmap
        lda (off),y
        sta src+1
        jsr nextmap
        lda (off),y
        sta seen
        ldx row
        lda rowslo,x
        clc
        adc dcol
        sta dst
        lda rowshi,x
        adc #$5c
        sta dst+1
        ldx seen
        lda sets,x
        sta (dst),y
        lda dst+1
        clc
        adc #$d8-$5c
        sta dst+1
        lda sets+256,x
        sta (dst),y
        ldx row
        lda #0
        sta seen
        lda dcol
        asl
        asl
        asl
        rol seen
        clc
        adc rowblo,x
        sta dst
        lda rowbhi,x
        adc seen
        adc #$40
        sta dst+1
        COPY8
        rts
nextmap:lda off
        clc
        adc #<3360
        sta off
        lda off+1
        adc #>3360
        sta off+1
        rts

        .include "scan.inc"
:       lda #8                  ; one round is over: show the number
        sta spage
        lda cnt+1
        cmp #>1216
        bne :+
        lda cnt
        cmp #<1216
        bne :+
        lda #<38911             ; the first byte belongs to nobody
        sta num
        lda #>38911
        sta num+1
        bne conv
:       ldx #5
:       asl cnt
        rol cnt+1
        dex
        bne :-
        lda cnt
        sta num
        lda cnt+1
        sta num+1
conv:   lda #0
        sta cnt
        sta cnt+1
        sta seen
        ldx #0
dig:    ldy #0
:       lda num
        sec
        sbc tenlo,x
        sta digit
        lda num+1
        sbc tenhi,x
        bcc dout
        sta num+1
        lda digit
        sta num
        iny
        bne :-
dout:   tya
        bne dshow
        cpx #4
        beq dshow
        lda seen
        bne dshow
        lda #32
        bne dput
dshow:  inc seen
        tya
        ora #48
dput:   sta TEXT+23*40+9,x
        inx
        cpx #5
        bne dig
        rts
tenlo:  .byte <10000, <1000, <100, 10, 1
tenhi:  .byte >10000, >1000, 0, 0, 0

; ---- once per frame
irq:    pha
        txa
        pha
        tya
        pha
        lda #SPLIT
:       cmp $d012
        bne :-
        lda #$7e                ; a mode that does not exist: a black line, in which everything can change. Next row at 222
        sta $d011
        lda #BANKTEXT
        sta $dd00
        lda #$38
        sta $d018
        lda #0
        sta $d016
        lda #SPLIT+1
:       cmp $d012
        bne :-
        lda #$1e
        sta $d011
        asl $d019
        jsr camera
        lda #226                ; the rows below the town have gaps: text at 222, strip at 233, number at 243
:       cmp $d012
        bcs :-
        lda #$19
        sta $d011
        jsr say
        lda #236
:       cmp $d012
        bcs :-
        lda #$1b
        sta $d011
        jsr amove
        lda frame+1
        bne :+
        lda frame
        cmp #MUSGO
        bcc nomus
:       jsr musicplay
nomus:  jsr actors
:       bit $d011
        bmi :+
        lda $d012
        cmp #251
        bcc :-
:       lda #BANKTOWN
        sta $dd00
        ldx front
        lda d018,x
        sta $d018
        lda cam
        and #7
        eor #$17
        sta $d016
        lda #$3b
        sta $d011
        lda flip
        beq :+
        jsr colours
        jmp iend
:       jsr stream
iend:   jsr forget
        inc frame
        bne :+
        inc frame+1
:       lda $d012
        sta endline
        lda $d019
        and #1
        beq :+
        inc late
:       pla
        tay
        pla
        tax
        pla
        rti
d018:   .byte $70, $f8

        .include "camera.inc"
doflip: lda rcol
        sta fcol
        lda front
        eor #1
        sta front
        lda #1
        sta flip
cend:   rts
miss:   inc overrun
        bne :+
        inc overrun+1
:       jmp still

colours:ldx #39                 ; before the beam comes back: the upper 6 rows first, then the other 15
:       .repeat 6, i
        lda CBUF+i*40,x
        sta $d800+i*40,x
        .endrepeat
        dex
        bpl :-
        ldx #0
:       .repeat 3, i
        lda CBUF+240+i*200,x
        sta $d800+240+i*200,x
        .endrepeat
        inx
        cpx #200
        bne :-
        lda #0
        sta ready
        rts

; ---- people
actors: ldx swi                 ; does somebody take over a sprite?
        lda swtlo,x
        cmp frame
        bne anone
        lda swthi,x
        cmp frame+1
        bne anone
        ldy sws,x
        lda swx0,x
        sta px0,y
        lda swx1,x
        sta px1,y
        lda swx2,x
        sta px2,y
        lda swv0,x
        sta pv0,y
        lda swv1,x
        sta pv1,y
        lda swv2,x
        sta pv2,y
        lda swc,x
        sta $d027,y
        lda swd,x
        sta pdur,y
        lda #1
        sta pcnt,y
        lda swf,x
        sta pst,y
        sta pcur,y
        lda swy,x
        pha
        tya
        asl
        tay
        pla
        sta $d001,y
        inc swi
        jmp actors
anone:  rts
amove:  lda #0
        sta msb
        ldx #7
aloop:  lda px0,x
        clc
        adc pv0,x
        sta px0,x
        lda px1,x
        adc pv1,x
        sta px1,x
        lda px2,x
        adc pv2,x
        sta px2,x
        lda px1,x
        sec
        sbc cam
        sta t0
        lda px2,x
        sbc cam+1
        beq aleft
        cmp #1
        bne ahide
        lda t0
        cmp #335-256
        bcs ahide
        sec
        bcs aput
aleft:  lda t0
        cmp #8
        bcc ahide
        clc
        bcc aput
ahide:  lda #0
        sta t0
        clc
aput:   rol msb
        txa
        asl
        tay
        lda t0
        sta $d000,y
        dex
        bpl aloop
        lda msb
        sta $d010
        lda frame+1
        bne :+
        lda frame
        cmp #190
        bcc :++
:       lda nospr
        sta $d015
:       rts

stream: lda frame               ; one person per frame gets the picture again, from the memory
        and #7
        tax
        dec pcnt,x
        bne :+
        lda pdur,x
        sta pcnt,x
        inc pcur,x
        ldy pcur,x
        lda frhi,y
        bne :+
        lda pst,x
        sta pcur,x
:       ldy pcur,x
        lda frlo,y
        sta ip
        lda frhi,y
        sta ip+1
        lda patlo,x
        sta stq+1
        sta stq2+1
        sta stq3+1
        lda pathi,x
        sta stq+2
        sta stq2+2
        sta stq3+2
        ldy #62
:       lda (ip),y
stq:    sta $ffff,y
        dey
        lda (ip),y
stq2:   sta $ffff,y
        dey
        lda (ip),y
stq3:   sta $ffff,y
        dey
        bpl :-
        rts
patlo:  .repeat 7, i
        .byte <($5a40+i*64)
        .endrepeat
        .byte $80
pathi:  .repeat 7, i
        .byte >($5a40+i*64)
        .endrepeat
        .byte $5f

        .include "forget.inc"
        .segment "START"         ; not under the BASIC ROM
        .include "cold.inc"
        .code
; ---- the machine speaks
say:    ldx sayi
        lda saytlo,x
        cmp frame
        bne stype
        lda saythi,x
        cmp frame+1
        bne stype
        lda sayalo,x
        sta sayp
        lda sayahi,x
        sta sayp+1
        inc sayi
        lda #32
        ldx #37
:       sta TEXT+21*40+1,x
        dex
        bpl :-
        lda #0
        sta sayx
        lda #1
        sta sayon
        rts
stype:  lda sayon
        beq sblink
        lda frame
        and #1
        bne :+
        ldy sayx
        lda (sayp),y
        bmi sfull
        sta TEXT+21*40+1,y
        lda #160
        sta TEXT+21*40+2,y
        inc sayx
:       rts
sfull:  lda #0
        sta sayon
sblink: ldy sayx
        lda frame
        and #$10
        asl
        asl
        asl
        ora #32
        sta TEXT+21*40+1,y
        rts

rowslo: .repeat ROWS, i
        .byte <(i*40)
        .endrepeat
rowshi: .repeat ROWS, i
        .byte >(i*40)
        .endrepeat
rowblo: .repeat ROWS, i
        .byte <(i*320)
        .endrepeat
rowbhi: .repeat ROWS, i
        .byte >(i*320)
        .endrepeat
maplo:  .repeat ROWS, i
        .byte <(MAPS+i*160)
        .endrepeat
maphi:  .repeat ROWS, i
        .byte >(MAPS+i*160)
        .endrepeat
        .align 256
sets:   .incbin "gen_sets.bin"
nospr:  .byte $ff
px0:    .res 8
px1:    .res 8
px2:    .res 8
pv0:    .res 8
pv1:    .res 8
pv2:    .res 8
pdur:   .res 8, 1
pcnt:   .res 8, 1
pst:    .res 8
pcur:   .res 8
        .include "gen_data.inc"
