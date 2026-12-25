; Test of the loader: reads the whole stream while an interrupt works in every frame, checks each byte. Results at $0340.
        .export start
        .zeropage
ld_src: .res 2
ld_cnt: .res 1
ld_x:   .res 1
        .segment "BASIC"
        .word nxt
        .word 10
        .byte $9e, "4109", 0
nxt:    .word 0
        .include "disk.inc"
R       = $0340                         ; "LT", frames, sectors (2), errors (2), done
        .code
        .assert * = $100d, lderror, "start"
start:  ldx #15
        lda #0
:       sta R,x
        dex
        bpl :-
        jsr ld_init
        sta $ff3f
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$1b
        sta $ff06
        lda #180
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        lda #'L'
        sta R
        cli
loop:   ldy #0
nxb:    jsr ld_get
        ldx R+4
        bne :+
        sta $0400,y                     ; GOT: the first sector as it came
:       eor R+4                         ; each byte is its number in the sector, exclusive-or the sector's number
        sta tmp
        cpy tmp
        beq :+
        inc R+6
        bne :+
        inc R+7
:       iny
        bne nxb
        inc R+4
        bne :+
        inc R+5
:       lda R+4
        sta $ff19
        cmp #<TOTAL
        bne loop
        lda R+5
        cmp #>TOTAL
        bne loop
        lda #1
        sta R+8
        lda R+6
        ora R+7
        beq :+
        lda #$32                        ; red: errors
        .byte $2c
:       lda #$55                        ; green: all right
        sta $ff19
:       jmp :-
irq:    pha
        txa
        pha
        lda $ff09
        sta $ff09
        inc R+2
        bne :+
        inc R+3
:       ldx LOAD                        ; as long as music or an effect would take
:       dex
        bne :-
        pla
        tax
        pla
        rti
LOAD:   .byte 200
tmp:    .res 3
        .res 0
        .include "../../tools/load.inc"
drvcode:.incbin "../build/drive.bin"
drv51:  .incbin "../build/drive51.bin"
drvmax  = 832                           ; both are shorter
