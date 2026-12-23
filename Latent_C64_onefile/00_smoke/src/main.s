; Latent C64 toolchain smoke test (not a production).
; Stable raster (double interrupt), two colours per line in the opened upper border, eight sprites in the
; opened lower border, a 440 Hz tone that toggles every 25 frames, and a debug block at $0340.
; Build: node tools/build.mjs 00_smoke
        .export start

frame   = $0344                 ; debug block: "DBG!", frame, overruns, last raster line of the work
overrun = $0346
endline = $0348
BARLINE = 20                    ; the first interrupt; bars start two lines later

        .zeropage
sa:     .res 1
sx:     .res 1
sy:     .res 1
ticks:  .res 1
busy:   .res 1

        .segment "BASIC"        ; 10 SYS2061
        .word next
        .word 10
        .byte $9e, "2061", 0
next:   .word 0

        .code
start:  sei
        lda #$35                ; RAM under BASIC and KERNAL, I/O stays visible
        sta $01
        ldx #$ff
        txs
        lda #$7f                ; no CIA interrupts
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        ldx #0
clear:  lda #$20
        sta $0400,x
        sta $0500,x
        sta $0600,x
        sta $06e8,x
        lda #14
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $dae8,x
        inx
        bne clear
        ldx #textend-text-1
print:  lda text,x
        sta $0400+10*40+7,x
        dex
        bpl print
        ldx #62                 ; one solid sprite block with a hole pattern at $0380
spr:    lda sprite,x
        sta $0380,x
        dex
        bpl spr
        ldx #7
sprpos: lda #$0e                ; $0380/64
        sta $07f8,x
        txa
        clc
        adc #1
        sta $d027,x
        txa
        asl
        tay
        lda sprx,x
        sta $d000,y
        lda #252
        sta $d001,y
        dex
        bpl sprpos
        lda #%11000000
        sta $d010
        lda #$ff
        sta $d015
        lda #0
        sta $d017
        sta $d01b
        sta $d01c
        sta $d01d
        sta $3fff               ; the idle byte: nothing visible in the open border
        sta $d021
        lda #11
        sta $d020
        ldx #3
mark:   lda dbg,x
        sta $0340,x
        dex
        bpl mark
        lda #0
        ldx #11
zero:   sta $0344,x
        dex
        bpl zero
        ldx #24                 ; SID: triangle, full sustain, 440 Hz: 440 * 2^24 / 985248 = 7493
sidclr: sta $d400,x
        dex
        bpl sidclr
        sta ticks
        sta busy
        lda #<7493
        sta $d400
        lda #>7493
        sta $d401
        lda #$00
        sta $d405
        lda #$f0
        sta $d406
        lda #$0f
        sta $d418
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #$1b
        sta $d011
        lda #BARLINE
        sta $d012
        lda #1
        sta $d01a
        asl $d019
        cli
main:   lda frame               ; a loop whose length changes every frame, made of 2 to 7 cycle
        and #15                 ; instructions: the interrupt has to arrive at changing moments
        tax
:       dex
        bpl :-
        inc $02f0,x
        lda ($f0),y
        nop
        jmp main

nmi:    rti

; first interrupt: up to 7 cycles late. The second one arrives while NOPs run: at most 1 cycle late.
irq1:   sta sa
        stx sx
        sty sy
        lda #<irq2
        sta $fffe
        lda #>irq2
        sta $ffff
        inc $d012
        asl $d019
        tsx
        cli
        .repeat 24
        nop
        .endrepeat

        .segment "PAGED"        ; starts on a page: a branch across a page would cost one more cycle
irq2:   txs
        ldx #8
:       dex
        bne :-
        bit $00
        lda $d012
        cmp $d012               ; still the same line? then one cycle more
        beq :+
:       ldy #0                  ; from here on every frame runs on the same cycle
barloop:
        lda bars,y              ; 4
        sta $d021               ; 4
        ldx #4                  ; 2
:       dex                     ; 4*5-1 = 19
        bne :-
        lda #0                  ; 2
        sta $d021               ; 4
        ldx #3                  ; 2
:       dex                     ; 3*5-1 = 14
        bne :-
        nop                     ; 2
        bit $00                 ; 3
        iny                     ; 2
        cpy #20                 ; 2
        bne barloop             ; 3      = 63, one line
        .assert >irq2 = >*, error, "bar loop crosses a page"
        lda #<irq3
        sta $fffe
        lda #>irq3
        sta $ffff
        lda #249
        sta $d012
        asl $d019
        lda busy                ; the frame's work: tone and counters
        beq :+
        inc overrun
:       inc busy
        inc ticks
        lda ticks
        cmp #25
        bne :+
        lda #0
        sta ticks
        lda gate
        eor #1
        sta gate
        sta $d404
:       inc frame
        bne :+
        inc frame+1
:       lda $d012
        sta endline
        dec busy
        jmp leave

        .code
irq3:   sta sa                  ; line 249: 24 rows, so the border never closes
        stx sx
        sty sy
        lda #$13
        sta $d011
        lda #<irq4
        sta $fffe
        lda #>irq4
        sta $ffff
        lda #255
        sta $d012
        asl $d019
        jmp leave

irq4:   sta sa
        stx sx
        sty sy
        lda #$1b
        sta $d011
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #BARLINE
        sta $d012
        asl $d019
leave:  lda sa
        ldx sx
        ldy sy
        rti

        .rodata
dbg:    .byte "DBG!"
bars:   .byte 6,6,4,4,14,14,3,3,13,13,1,1,7,7,10,10,8,8,2,2
sprx:   .byte 32,64,96,128,160,192,<256,<288
text:   .byte 12,1,20,5,14,20,32,3,54,52,32,19,13,15,11,5,32,20,5,19,20     ; screen codes
textend:
sprite: .repeat 21, I
        .if I < 3 .or I > 17
        .byte $ff,$ff,$ff
        .else
        .byte $f0,$3c,$0f
        .endif
        .endrepeat

        .data
gate:   .byte $10
