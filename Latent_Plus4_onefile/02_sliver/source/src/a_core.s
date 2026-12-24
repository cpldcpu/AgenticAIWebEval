; SLIVER, a demo for the Commodore Plus/4 by Latent, 2026
; The resident part: start, interrupts, loader, text.
        .include "core.inc"
        .export start, tcol
        .import script, music, play, musicinit, decrunch, vecinit, tiger, tigerend
        .export get_crunched_byte
dbgf    = $0344                 ; debug block: "DBG!", frame, late frames, time used (timer 2: start - end)

        .zeropage
fr:     .res 2                  ; frames since the music started
evec:   .res 2                  ; the effect: called once per frame, may take until the next one
busy:   .res 1
tp:     .res 2
tcol:   .res 1

        .segment "BASIC"        ; 10 SYS4109
        .word next
        .word 10
        .byte $9e, "4109", 0
next:   .word 0

        .code
start:  sei
        sta $ff3f
        ldx #$ff
        txs
        lda #$0b                ; screen off
        sta $ff06
        lda #0
        sta $ff19
        sta $ff15
        sta $ff16
        sta $ff17
        sta $ff11
        ldx #2
:       sta $00,x
        inx
        bne :-
        ldx #3
:       lda dbg,x
        sta $0340,x
        lda #0
        sta dbgf,x
        sta dbgf+4,x
        dex
        bpl :-
        jsr musicinit
        lda #0                  ; timer 2 runs, to measure the time
        sta $ff02
        sta $ff03
        jsr tiger
        WAIT 392
        jsr tigerend            ; its place is needed for the tables; the screen stays black
        lda #<CH                ; empty characters
        sta tp
        lda #>CH
        sta tp+1
        ldy #0
        tya
        ldx #$18
:       sta (tp),y
        iny
        bne :-
        inc tp+1
        dex
        bne :-
        ldx #0                  ; screen codes: rows 0-19, columns 4-35: column * 8 + (row & 7), rest empty
:       lda #EMPTY
        sta SCREEN,x
        sta SCREEN+$100,x
        sta SCREEN+$200,x
        sta SCREEN+$300,x
        lda #0
        sta COLOUR,x
        sta COLOUR+$100,x
        sta COLOUR+$200,x
        sta COLOUR+$300,x
        inx
        bne :-
@r:     lda rl,x
        sta tp
        lda rh,x
        sta tp+1
        txa
        and #7
        ldy #4
        clc
:       sta (tp),y
        adc #8
        iny
        cpy #36
        bne :-
        inx
        cpx #20
        bne @r
        ldx #0                  ; the font goes into the free characters of band 3
@fc:    txa
        and #3
        ora #4
        sta tp+1
        txa
        asl
        and #$f8
        ora tp+1                ; code = (n >> 2) * 8 + 4 + (n & 3)
        sta fcode,x
        inx
        cpx #NCHAR
        bne @fc
        ldx #0
fnl:    lda #0
        sta tp+1
        lda fcode,x
        asl
        rol tp+1
        asl
        rol tp+1
        asl
        rol tp+1
        sta tp
        lda tp+1
        clc
        adc #>(CH+$1000)
        sta tp+1
        stx tcol
        lda #0
        sta fs+2
        txa
        asl
        rol fs+2
        asl
        rol fs+2
        asl
        rol fs+2
        clc
        adc #<font
        sta fs+1
        lda fs+2
        adc #>font
        sta fs+2
        ldy #7
fs:     lda $ffff,y
        sta (tp),y
        dey
        bpl fs
        ldx tcol
        inx
        cpx #NCHAR
        bne fnl
        jsr vecinit
        lda #<nothing
        sta evec
        lda #>nothing
        sta evec+1
        lda fr                  ; the change happens right after a frame of the picture
:       cmp fr
        beq :-
        sei
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #>CH
        sta $ff13
        lda #$98                ; 256 characters, multicolour, 40 columns
        sta $ff07
        lda #0
        sta $ff12
        lda #>COLOUR
        sta $ff14
        lda #<(3+ROWS*8)        ; the first one is at the end of the picture
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
        lda #$1b
        sta $ff06
        cli
        jmp script
NCHAR   = 45
EMPTY   = 4                     ; the space of the font: empty in every band? see row 0-19: band 1, 2 use column 0, row 4
dbg:    .byte "DBG!"
nothing: rts
rl:     .repeat 20,I
        .byte <(SCREEN+I*40)
        .endrepeat
rh:     .repeat 20,I
        .byte >(SCREEN+I*40)
        .endrepeat
fcode:  .res NCHAR

; ---------------------------------------------------------------- interrupts
; The raster lines after the picture are left out, and come back as border, half of them below and half above. There the CPU is
; nearly twice as fast.
SKIP    = 200-ROWS*8            ; lines too many: 171 -> 202, and 31 more in the border
irq:    pha
        lda $ff09
        sta $ff09
        txa
        pha
        ldx bi                  ; the colour bands and the character sets of the picture
        bmi @other
        lda bset,x
        pha
        lda bcol,x
        nop                     ; to the right end of the line: the picture's colour, then the border's
        nop
        nop
        nop
        nop
        nop
        sta $ff15
        sta $ff19
        nop                     ; the characters change in the next line
        nop
        nop
        nop
        pla
        sta $ff13
        inc bi
        ldx bi
        lda blin,x
        sta $ff0b
        cmp #<(3+ROWS*8)
        bne :+
        lda #$80
        sta bi
:       pla
        tax
        pla
        rti
@other: lda $ff0b
        cmp #<(3+ROWS*8)
        beq @pic
        cmp #224
        beq @low
        cmp #253
        beq @sync
        lda #<(290-256-SKIP/2+2) ; a frame has exactly 312 lines; line 290: upper border
        sta $ff1d
        ldx #0
        stx bi
        lda blin
        sta $ff0b
        lda #2
        sta $ff0a
        pla
        tax
        pla
        rti
@sync:  lda bcol0               ; out of sight: the colour above the picture, and the second half of the music's frame
        sta $ff15
        sta $ff19
        lda #<290
        sta $ff0b
        lda #3
        sta $ff0a
        tya
        pha
        jsr play
        pla
        tay
        pla
        tax
        pla
        rti
@low:   lda #224-SKIP/2+1       ; lower border
        sta $ff1d
        lda #253
        sta $ff0b
        pla
        tax
        pla
        rti
@pic:   lda #202                ; end of the picture
        sta $ff1d
        lda #>CH
        sta $ff13
        lda #224
        sta $ff0b
        tya
        pha
        cli
        inc fr
        bne :+
        inc fr+1
:       inc dbgf
        bne :+
        inc dbgf+1
:       jsr music
        ldx bpk                 ; one band flashes on every beat
        bmi @nb
        ldy fb
        lda pulse,y
        clc
        adc bpc
        sta bcol,x
@nb:    inc fb
        lda fb
        cmp #BEAT
        bne :+
        lda #0
        sta fb
:       inc todo                ; pictures to draw: a slow one borrows time from the next
        lda busy
        beq @go
        lda todo
        cmp #3                  ; the last one still runs: normal
        bcc irqexit
        inc dbgf+2              ; more than a frame behind
        cmp #5
        bcc irqexit
        dec todo                ; give one up
        inc dbgf+3
        jmp irqexit
@go:    inc busy
@more:  lda $ff02
        sta t0
        lda $ff03
        sta t0+1
        jsr effect
        lda t0                  ; time used, 1/886724 s
        sec
        sbc $ff02
        sta dbgf+4
        lda t0+1
        sbc $ff03
        sta dbgf+5
        dec todo
        bne @more
        dec busy
        lda todo                ; one came in between
        bne @go
irqexit:
        pla
        tay
        pla
        tax
        pla
        rti
t0:     .res 2
todo:   .byte 0
bi:     .byte $80
fb:     .byte 0                 ; frame in the beat
bpk:    .byte $ff               ; the band that flashes, and its colour
bpc:    .byte 0
pulse:  .byte $30,$30,$20,$20,$20,$10,$10,$10,$10,$10,0,0,0,0,0,0,0,0,0,0
effect: jmp (evec)
; ---------------------------------------------------------------- script helpers
waitfr: sta wl+1                ; A/X: frame number
        stx wh+1
wfl:    lda fr+1
wh:     cmp #0
        bcc wfl
        bne wfr
        lda fr
wl:     cmp #0
        bcc wfl
wfr:    rts
seteff: sei
        sta evec
        stx evec+1
        cli
        rts
; colour bands A/X: colour above the picture, the number of the band that flashes or $80, then line, colour; ..., 0. The character sets change at lines 66 and 130.
bands:  sta tp
        stx tp+1
        ldy #0
        lda #$ff
        sta bpk
        lda (tp),y
        sta tcol
        iny
        lda (tp),y
        pha
        ldx #0                  ; built beside the table in use
        iny
@l:     lda (tp),y
        beq @all
        sta nlin,x
        iny
        lda (tp),y
        sta ncol,x
        iny
        inx
        bne @l
@all:   lda #<(3+ROWS*8)
        sta nlin,x
        stx tp
:       lda $ff1d               ; in the lower border, after its jump: no interrupt is near, and the table is not in use
        cmp #228
        bcc :-
        cmp #240
        bcs :-
        lda $ff1c
        lsr
        bcs :-
        sei
        lda tcol
        sta bcol0
        ldx tp
@c:     lda nlin,x
        sta blin,x
        ldy #>CH+16             ; which set follows this line?
        cmp #130
        bcs :+
        ldy #>CH+8
        cmp #66
        bcs :+
        ldy #>CH
:       tya
        sta bset,x
        lda ncol,x
        sta bcol,x
        dex
        bpl @c
        pla
        tax
        bmi :+
        lda bcol,x
        sta bpc
:       stx bpk
        cli
        rts
NBAND   = 16
bcol0:  .byte 0
blin:   .byte 66,130,<(3+ROWS*8)
        .res NBAND-3
bcol:   .res NBAND
bset:   .byte >CH+8,>CH+16
        .res NBAND-2
nlin    = $0360
ncol    = $0380
depack: sta gb+1                ; A/X: end of the packed data
        stx gb+2
        jmp decrunch
get_crunched_byte:
        lda gb+1
        bne :+
        dec gb+2
:       dec gb+1
gb:     lda $ffff
        rts

clear:  lda #0                  ; the picture empty; the characters 32-63 of every column in band 3 hold the font
        ldx #0
:       .repeat 16,I
        sta CH+I*$100,x
        .endrepeat
        inx
        bne :-
        sta tp
        lda #>(CH+$1000)
        sta tp+1
        ldx #32
@c:     ldy #31
        lda #0
:       sta (tp),y
        dey
        bpl :-
        lda tp
        clc
        adc #64
        sta tp
        bcc :+
        inc tp+1
:       dex
        bne @c
        rts

; text A/X, centred in the lowest row: colour, length, characters; with length 0 the row is emptied
textout: sta tp
        stx tp+1
        ldy #0
        lda (tp),y
        pha
        lda #EMPTY
        ldy #39
:       sta SCREEN+20*40,y
        dey
        bpl :-
        pla
        ldy #39
:       sta COLOUR+20*40,y
        dey
        bpl :-
        ldy #1
        lda (tp),y
        beq tx_r
        tax
        lda #40
        sec
        sbc (tp),y
        lsr
        sta tcol
tx_l:     iny
        lda (tp),y
        sty tpy+1
        tay
        lda fcode,y
        ldy tcol
        sta SCREEN+20*40,y
        inc tcol
tpy:    ldy #0
        dex
        bne tx_l
tx_r:     rts
font:   .incbin "../gen/font.bin"
