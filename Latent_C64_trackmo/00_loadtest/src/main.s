; Test of the loader: reads the whole stream while an interrupt works in every frame, checks each byte. Results at $0340.
        .export start
        .zeropage
ld_src: .res 2
ld_cnt: .res 1
ld_t:   .res 1
ld_bank:.res 1
tmp:    .res 1
        .segment "BASIC"
        .word nxt
        .word 10
        .byte $9e, "2061", 0
nxt:    .word 0
        .include "disk.inc"
R       = $0340                         ; "L", frames (2), sectors (2), errors (2), done
ld_buf  = $0200
drvmax  = 832
        .code
start:  ldx #15
        lda #0
:       sta R,x
        dex
        bpl :-
        jsr ld_init
        lda #$35
        sta $01
        lda #$7f
        sta $dc0d
        lda $dc0d
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$1b
        sta $d011
        lda #100
        sta $d012
        lda #1
        sta $d01a
        sta $d019
        lda #'L'
        sta R
        cli
loop:   ldy #0
nxb:    jsr ld_get
        eor R+3                         ; each byte is its number in the sector, exclusive-or the sector's number
        sta tmp
        cpy tmp
        beq :+
        inc R+5
        bne :+
        inc R+6
:       iny
        bne nxb
        inc R+3
        bne :+
        inc R+4
:       lda R+3
        sta $d020
        cmp #<TOTAL
        bne loop
        lda R+4
        cmp #>TOTAL
        bne loop
        lda #1
        sta R+7
        lda R+5
        ora R+6
        beq :+
        lda #2                          ; red: errors
        .byte $2c
:       lda #5                          ; green: all right
        sta $d020
:       jmp :-
irq:    pha
        txa
        pha
        lda #1
        sta $d019
        inc R+1
        bne :+
        inc R+2
:       ldx #LOAD                       ; as long as music or an effect would take
l2:     .repeat 20
        nop
        .endrepeat
        dex
        bne l2
        pla
        tax
        pla
        rti
        .include "load.inc"
drvcode:.incbin "../build/drive.bin"
