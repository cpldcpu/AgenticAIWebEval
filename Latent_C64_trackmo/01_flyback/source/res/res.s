; FLYBACK, resident part ($0800-$1FFF): obeys the script on the disk, unpacks from the disk while music and pictures go on. After the resident part of
; Gallery (Plus/4 trackmo 01). Commands: 0 packed piece (Exomizer, backwards, knows its place), 1 address: call it, 2 row: wait for the music to reach it.
; The main program runs with all memory visible ($01 = $34); interrupts switch the I/O area on themselves.
LDSPLIT = 1
        .include "bars.inc"
        .include "disk.inc"
        .export main, get_crunched_byte, fr, mon, ld_bank, drvcode, black, blackc, irqin, irqout, mplay, mstart, waitrow, ld_get, nmi, sleep, bcol, rnd
        .import decrunch
ld_buf  = $0200
drvmax  = 832
        .segment "ZEROPAGE": zeropage
ld_src: .res 2
ld_cnt: .res 1
ld_t:   .res 1
ld_bank:.res 1
        .res 1
        .res 10                         ; $08-$11: the unpacker
fr:     .res 1                          ; frames
mon:    .res 1                          ; music on
bcol:   .res 1                          ; colour of the empty screen
ra:     .res 1
        .segment "INIT"
        .include "../../../tools/load.inc"
        .segment "INIT"
drvcode:.incbin "../build/drive.bin"
        .segment "RES"
main:   jsr getb                        ; the script
        tay
        beq @piece
        dey
        bne @wait
        jsr getb
        sta @call+1
        jsr getb
        sta @call+2
@call:  jsr $ffff
        jmp main
@piece: jsr decrunch
        jmp main
@wait:  jsr getb
        pha
        jsr getb
        tax
        pla
        jsr waitrow
        jmp main
get_crunched_byte:                      ; the unpacker needs carry and overflow as they were
        php
        jsr getb
        plp
        rts
getb:   pha
        lda #$35
        sta $01
        pla
        jsr ld_get
        pha
        lda #$34
        sta $01
        pla
        rts
; until the music has played A + 256 * X rows
waitrow:sta @lo+1
        stx @hi+1
@w:     lda row+1
@hi:    cmp #0
        bcc @w
        bne @ok
        lda row
@lo:    cmp #0
        bcc @w
@ok:    rts
sleep:  lda fr                          ; X frames
:       cmp fr
        beq :-
        dex
        bne sleep
        rts
rnd:    lda ra                          ; a random byte
        asl
        bcc :+
        eor #$1d
:       sta ra
        rts
mstart: sei
        lda #$35
        sta $01
        jsr musicinit
        jsr musicplay                   ; from here on row is not negative
        lda #1
        sta mon
        lda #$34
        sta $01
        cli
        rts
mplay:  inc fr
        lda mon
        beq :+
        jmp musicplay
:       rts
nmi:    rti
irqin:  .byte 0
irqout: pla
        sta $01
        pla
        tay
        pla
        tax
        pla
        rti
; ---- nothing but one colour (bcol) on the whole television picture; music goes on
black:  lda #0
        sta bcol
blackc: php
        sei
        lda #$35
        sta $01
        lda #<blk
        sta $fffe
        lda #>blk
        sta $ffff
        lda #250
        sta $d012
        lda #0
        sta $d015
        sta $d011
        lda bcol
        sta $d020
        lda #1
        sta $d01a
        sta $d019
        lda #$34
        sta $01
        plp
        rts
blk:    pha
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
        lda bcol
        sta $d020
        jsr mplay
        jmp irqout
        .if SEEK
        .export seek
; for tests: start the music and run it up to row SEEK without waiting
seek:   jsr mstart
        sei
        lda #$35
        sta $01
:       jsr mplay
        lda row+1
        cmp #>(SEEK - 4)
        bcc :-
        bne :+
        lda row
        cmp #<(SEEK - 4)
        bcc :-
:       lda #$34
        sta $01
        cli
        rts
        .endif
        .include "../song/player.s"
