; ---- the slow beam: the display is off, so the whole television picture has the border's colour, and all 63 cycles of a line are free
; FLYBACK, part BEAM. run: draws until the picture is an even white, returns with a white screen
        .include "res.inc"
        .export run
        .zeropage
sa:     .res 1
sx:     .res 1
sy:     .res 1
s01:    .res 1
        .segment "PAGED"
        .align 256
shade:  .incbin "shade.bin"             ; one page per brightness: the rows of a line 23, 12 and 6 raster lines high
bands:  .res 48
        .segment "DATA"
beamdat:.incbin "beam.bin"
        .include "beam_n.inc"
BDELAY = 7
BNOPS = 2
        .zeropage
bp:     .res 2                          ; this frame's record
sp1:    .res 2
band:   .res 1
bleft:  .res 2
isthin: .res 1
        .segment "PAGED"
        .align 256
; Thick lines, entered on a fixed cycle. Y = row in the page of shades
thick:  lda #$ff
        sta band
        lda #0
        sta sp1
        ldx #2                          ; colour changes on cycle 7, left of the picture
:       dex
        bne :-
        nop
        jmp tnext
tline:  lda (sp1),y                     ; 5
        sta $d020                       ; 4
        iny                             ; 2
t1:     cpy #23                         ; 2
        beq tnext                       ; 2, 3 at the end
        ldx #8                          ; 2 + 8*5-1 = 41
:       dex
        bne :-
        nop
        nop
        jmp tline                       ; 3    = 63
tnext:  inc band                        ; 16 so far; 5
        ldx band                        ; 3
        lda bands,x                     ; 4
        bmi tdone                       ; 2
        sta sp1+1                       ; 3
t2:     ldy #0                          ; 2
t3:     cpx #99                         ; 2    the line under the beam?
        beq thead                       ; 2
        ldx #3                          ; 16
:       dex
        bne :-
        nop
        bit $00
        jmp tline                       ;      = 63
tdone:  jmp beamend
thead:  ldx #3                          ; 40 so far; 16
:       dex
        bne :-
        nop
sh1:    jmp slide1                      ; 3 + 2 + shift = 63 + shift
slide1: .byte $c9, $c9, $c9, $c9, $c9, $c9, $c5, $ea    ; entry n takes 9 - n cycles
hline:
hslots: .repeat 7
        lda shade,y                     ; the page is the brightness (patched)
        sta $d020
        .endrepeat                      ; 56
        iny
h1:     cpy #23
        bne hline                       ; 63
sh2:    jmp slide2                      ; 62 so far; 3 + 9 - shift
slide2: .byte $c9, $c9, $c9, $c9, $c9, $c9, $c5, $ea
        inc band
        ldx band
        lda bands,x
        bmi tdone
        sta sp1+1
t4:     ldy #1                          ; the next line's first row is as black as this one's last
        ldx #5
:       dex
        bne :-
        nop
        nop
        jmp tline                       ;      = 126 - shift
; Thin lines: runs (number of raster lines, colour)
thin:   ldy #0
        lda (bp),y
        sta band
        iny
        lda (bp),y
        iny
rline:  sta $d020                       ; 4
        dec band                        ; 5
        beq rnext                       ; 2
        ldx #9                          ; 46
:       dex
        bne :-
        bit $00
        jmp rline                       ;      = 63
rnext:  lda (bp),y                      ; 12 so far; 5
        beq tdone2                      ; 2
        sta band                        ; 3
        iny                             ; 2
        lda (bp),y                      ; 5
        iny                             ; 2
        ldx #5                          ; 26
:       dex
        bne :-
        bit $00
        jmp rline                       ;      = 63
tdone2: jmp beamend
        .assert >* = >thick, error, "the beam's code crosses a page"

        .code
run:    jsr black                       ; the snow is gone
        ldx #30
        jsr sleep
        sei
        lda #$35
        sta $01
        ldx #24                         ; sound: a sawtooth, as the current in a deflection coil
        lda #0
:       sta $d400,x
        dex
        bpl :-
        lda #$f0
        sta $d406
        lda #$21
        sta $d404
        lda #$05
        sta $d40c
        lda #$20
        sta $d408
        lda #$0f
        sta $d418
        lda #<beamdat
        sta bp
        lda #>beamdat
        sta bp+1
        lda #<BEAMFRAMES
        sta bleft
        lda #>BEAMFRAMES
        sta bleft+1
        lda #0
        sta bskip
        jsr beamnext
        lda #<birq1
        sta $fffe
        lda #>birq1
        sta $ffff
        lda #0
        sta $d011
        lda #9
        sta $d012
        lda #1
        sta $d019
        lda #$34
        sta $01
        cli
:       lda bleft
        ora bleft+1
        bne :-
        lda #1
        sta bcol
        jmp blackc
birq1:  sta sa
        stx sx
        sty sy
        lda $01
        sta s01
        lda #$35
        sta $01
        lda #<birq2
        sta $fffe
        lda #>birq2
        sta $ffff
        lda #11
        sta $d012
        asl $d019
        tsx
        cli
        .repeat 60
        nop
        .endrepeat
        jmp *
        .segment "PAGED"
        .align 64
birq2:  txs
        ldx #8
:       dex
        bne :-
        bit $00
        lda $d012
        cmp $d012
        beq :+
:       ldx #BDELAY
:       dex
        bne :-
        .repeat BNOPS
        nop
        .endrepeat
        lda isthin
        bne :+
        jmp thick
:       jmp thin
        .code
beamend:lda #<birq1
        sta $fffe
        lda #>birq1
        sta $ffff
        lda #9
        sta $d012
        asl $d019
        inc fr
        jsr beamnext
        lda s01
        sta $01
        lda sa
        ldx sx
        ldy sy
        rti
; the next frame's record: pitch, then thick or thin lines
beamnext:
        lda bleft
        ora bleft+1
        bne :+
        rts
:       lda bleft
        bne :+
        dec bleft+1
:       dec bleft
        lda bskip                       ; the runs that were shown last
        clc
        adc bp
        sta bp
        bcc :+
        inc bp+1
:       lda #0
        sta bskip
        ldy #0
        lda (bp),y
        sta $d400
        iny
        lda (bp),y
        sta $d401
        iny
        lda (bp),y
        beq :+
        lda #$80                        ; the tick when a line begins
        sta $d40b
        lda #$81
        sta $d40b
:       iny
        lda (bp),y
        cmp #$ff
        beq @thin
        sta t2+1
        sta t4+1
        inc t4+1
        iny
        lda (bp),y
        sta t1+1
        sta h1+1
        iny
        lda (bp),y
        clc
        adc #<slide2
        sta sh2+1
        lda #7
        sec
        sbc (bp),y
        clc
        adc #<slide1
        sta sh1+1
        iny
        lda (bp),y
        sta t3+1
        iny
        ldx #0
        lda #$ff
        sta slast
:       lda (bp),y
        cmp slast                       ; no write where the colour stays: the newer VIC would show a grey dot
        sta slast
        beq :+
        lda #$20
        .byte $2c
:       lda #$3f
        sta hslots+4,x
        lda slast
        clc
        adc #>shade
        sta hslots+2,x
        iny
        txa
        clc
        adc #6
        tax
        cpx #42
        bne :--
        ldx #0
:       lda (bp),y
        iny
        cmp #$ff
        beq :+
        clc
        adc #>shade
        sta bands,x
        inx
        bne :-
:       sta bands,x
        lda #0
        sta isthin
        beq @on
@thin:  iny
        tya                             ; the display reads the runs from bp
        clc
        adc bp
        sta bp
        bcc :+
        inc bp+1
:       lda #1
        sta isthin
        ldy #0
:       lda (bp),y
        beq :+
        iny
        iny
        bne :-
:       iny
        iny
        sty bskip
        rts
@on:    tya                             ; this record is used up
        clc
        adc bp
        sta bp
        bcc :+
        inc bp+1
:       rts
bskip:  .byte 0
slast:  .byte 0
