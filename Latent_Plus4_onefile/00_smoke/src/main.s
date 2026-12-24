; Latent Plus/4 toolchain smoke test (not a production).
; A chart of all 121 colours, a stable raster below it with two colour changes per line, a 440 Hz tone that toggles
; every 25 frames, and a debug block at $0340. Nothing from the ROM is used, not even the character set.
; Build: node tools/build.mjs 00_smoke
        .export start

frame   = $0344                 ; debug block: "DBG!", frame, overruns, last raster line of the work
overrun = $0346
endline = $0348
COLOUR  = $0800                 ; attributes: bits 0-3 hue, bits 4-6 luminance
SCREEN  = $0c00
LINE1   = 205                   ; the CPU goes to its slow, even clock here
LINE2   = 208                   ; the interrupt that is made stable; bars from the next line on
BASE    = 40                    ; value of $FF1E at the earliest arrival; found with capture.mjs trace

        .zeropage
sa:     .res 1
sx:     .res 1
sy:     .res 1
ticks:  .res 1
busy:   .res 1
ptr:    .res 2
scr:    .res 2

        .segment "BASIC"        ; 10 SYS4109
        .word next
        .word 10
        .byte $9e, "4109", 0
next:   .word 0

        .code
start:  sei
        sta $ff3f               ; RAM under BASIC and KERNAL; the I/O area $FD00-$FF3F stays visible
        ldx #$ff
        txs
        lda #0
        tax
clear:  sta SCREEN,x            ; character 0 is empty
        sta SCREEN+$100,x
        sta SCREEN+$200,x
        sta SCREEN+$2e8,x
        inx
        bne clear
        lda #$71
clr2:   sta COLOUR,x
        inx
        cpx #80
        bne clr2
        ldx #textend-text-1
print:  lda text,x
        sta SCREEN+8,x
        dex
        bpl print
        lda #<(COLOUR+4*40+4)   ; the chart: 16 hues across, 8 luminances down, each 2 characters wide and 2 high
        sta ptr
        sta scr
        lda #>(COLOUR+4*40+4)
        sta ptr+1
        ora #$04
        sta scr+1
        ldx #0
row:    ldy #31
cell:   tya
        lsr
        sta ticks
        txa
        asl
        asl
        asl
        and #$70                ; X/2 is the luminance
        ora ticks
        sta (ptr),y
        lda #1                  ; the solid character
        sta (scr),y
        dey
        bpl cell
        lda ptr
        clc
        adc #40
        sta ptr
        sta scr
        bcc :+
        inc ptr+1
        inc scr+1
:       inx
        cpx #16
        bne row
        lda #>charset
        sta $ff13
        lda #$00                ; bit 2: characters and bitmaps from RAM, not ROM
        sta $ff12
        lda #$08                ; screen at $0800
        sta $ff14
        lda #$1b
        sta $ff06
        lda #$08
        sta $ff07
        lda #$00
        sta $ff15
        sta $ff19
        lda #$ff                ; no cursor
        sta $ff0c
        sta $ff0d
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
        sta ticks
        sta busy
        sta $ff11
        lda #<(1023-252)        ; 110840 / 440 = 252: the TED divides by 1023 - N
        sta $ff0e
        lda #>(1023-252)
        sta $ff12
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #LINE1
        sta $ff0b
        lda #$02                ; raster interrupt only, line below 256
        sta $ff0a
        sta $ff09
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

irq1:   pha
        lda #>charset + 2       ; bit 1: single clock, 57 cycles in every line
        sta $ff13
        lda #LINE2
        sta $ff0b
        lda #<irq2
        sta $fffe
        lda #>irq2
        sta $ffff
        lda #2
        sta $ff09
        pla
        rti

        .segment "PAGED"        ; starts on a page: a branch across a page would cost one more cycle
irq2:   sta sa
        stx sx
        sty sy
        lda $ff1e               ; where is the beam? four units are one cycle
        sec
        sbc #BASE
        lsr
        lsr
        sta skip+1
skip:   bpl skip+2              ; into the slide: the later we are, the shorter
        .res 14, $c9
        .byte $c5, $ea
        ldy #0                  ; from here on every frame runs on the same cycle
barloop:
        lda bars,y              ; 4
        sta $ff19               ; 4
        ldx #4                  ; 2
:       dex                     ; 4*5-1 = 19
        bne :-
        lda #0                  ; 2
        sta $ff19               ; 4
        ldx #2                  ; 2
:       dex                     ; 2*5-1 = 9
        bne :-
        nop                     ; 2
        nop                     ; 2
        iny                     ; 2
        cpy #24                 ; 2
        bne barloop             ; 3      = 57, one line
        .assert >irq2 = >*, error, "bar loop crosses a page"
        lda #>charset           ; fast clock again
        sta $ff13
        lda #LINE1
        sta $ff0b
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #2
        sta $ff09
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
        lda $ff11
        eor #$18                ; voice 1 on, volume 8
        sta $ff11
:       inc frame
        bne :+
        inc frame+1
:       lda $ff1d
        sta endline
        dec busy
        lda sa
        ldx sx
        ldy sy
        rti

        .rodata
dbg:    .byte "DBG!"
bars:   .byte $02,$12,$22,$32,$42,$52,$62,$72,$75,$65,$55,$45,$35,$25,$15,$05
        .byte $06,$16,$26,$36,$46,$56,$66,$76
        .enum                   ; character numbers in the set below
        C0
        SOLID
        CL
        CA
        CT
        CE
        CN
        CP
        CU
        CS
        CD
        C4
        CM
        CO
        CK
        .endenum
text:   .byte CL,CA,CT,CE,CN,CT,0,CP,CL,CU,CS,CD,C4,0,CS,CM,CO,CK,CE,0,CT,CE,CS,CT
textend:
        .segment "CHARSET"
charset:
        .byte 0,0,0,0,0,0,0,0
        .byte 255,255,255,255,255,255,255,255
        .byte %01100000,%01100000,%01100000,%01100000,%01100000,%01100000,%01111110,0
        .byte %00111100,%01100110,%01100110,%01111110,%01100110,%01100110,%01100110,0
        .byte %01111110,%00011000,%00011000,%00011000,%00011000,%00011000,%00011000,0
        .byte %01111110,%01100000,%01100000,%01111100,%01100000,%01100000,%01111110,0
        .byte %01100110,%01110110,%01111110,%01111110,%01101110,%01100110,%01100110,0
        .byte %01111100,%01100110,%01100110,%01111100,%01100000,%01100000,%01100000,0
        .byte %01100110,%01100110,%01100110,%01100110,%01100110,%01100110,%00111100,0
        .byte %00111100,%01100110,%01100000,%00111100,%00000110,%01100110,%00111100,0
        .byte %00000110,%00000110,%00001100,%00011000,%00110000,%01100000,%01100000,0
        .byte %00001100,%00011100,%00111100,%01101100,%01111110,%00001100,%00001100,0
        .byte %01100011,%01110111,%01111111,%01101011,%01100011,%01100011,%01100011,0
        .byte %00111100,%01100110,%01100110,%01100110,%01100110,%01100110,%00111100,0
        .byte %01100110,%01101100,%01111000,%01110000,%01111000,%01101100,%01100110,0
