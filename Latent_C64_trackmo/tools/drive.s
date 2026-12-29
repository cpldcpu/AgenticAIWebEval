; Program for the 1541, and with -D D1551 for the 1551: streams the tracks 1-16 and 19-35 in a fixed order, 256 bytes per sector, with read-ahead of one sector.
; It uses nothing of the drive's ROM. Loaded to $0460 with M-W, started with M-E.
; 1551: parallel; the computer turns its line round (port C bit 7 here), the drive puts out the next byte and turns its own (bit 3).
; 1541, lines ($1800): bit 1 DATA out, bit 3 CLK out, bit 4 ATN answer, bit 7 ATN in. CLK low = busy.
; The computer clocks with ATN: each edge brings two bits, CLK the lower one; the first edge of a byte is falling, low bits first.
        .include "disk.inc"             ; TOTAL = number of sectors in the stream; IL21, IL19, IL18, IL17: steps from sector to sector
        .ifdef D1551
MOTOR   = $01                           ; stepper, motor, lamp, bit rate: the same bits in both drives
DISK    = $4001
        .else
MOTOR   = $1c00
DISK    = $1c01
        .endif
.macro NEXT                             ; wait for the next byte from the disk
        .local l
        .ifdef D1551
l:      bit $01
        bpl l
        .else
l:      bvc l
        clv
        .endif
        lda DISK
.endmacro
GCR     = $0300                         ; 325 bytes as they come from the disk
BUF     = $0200
trk     = $10
want    = $11
sct     = $12
nsec    = $13
left    = $14
il      = $19
todo    = $15                           ; 16 bits
hi      = $17
src     = $1a
sum     = $1c
g       = $20                           ; 5 bytes from the disk
d       = $28                           ; 4 bytes out of them
t       = $2c
        .org $0460
start:  sei
        cld
        ldx #$ff
        txs
        .ifdef D1551
        lda #$ff                        ; data lines: out
        sta $4003
        lda $4002
        and #$f7
        sta ack0+1
        sta $4002
        ora #$08
        sta ack1+1
        lda $22                         ; the DOS notes here where the head is
        sta trk
        lda MOTOR
        and #$f7
        ora #$04                        ; motor and lamp on
        sta MOTOR
        .else
        lda #$08
        sta $1800
        lda #$1a                        ; the ports' directions, as the DOS sets them
        sta $1802
        lda #$6f
        sta $1c02
        lda #0
        sta $1c03
        lda #$ee                        ; read mode, byte ready goes to the V flag
        sta $1c0c
        lda $22
        sta trk
        lda MOTOR
        ora #$0c
        sta MOTOR
        .endif
        ldx #50                         ; half a second to spin up
        jsr wait
        lda #<TOTAL
        sta todo
        lda #>TOTAL
        sta todo+1
        lda #0
        sta want
track:  inc want                        ; the next track; 17 and 18 hold the starter and the directory
        lda want
        cmp #17
        bne :+
        lda #19
        sta want
:       jsr seek
        lda #0
        sta sct
        lda nsec
        sta left
sector: jsr read
        bcs sector                      ; not found or damaged: again
        jsr send
        lda todo
        bne :+
        dec todo+1
:       dec todo
        lda todo
        ora todo+1
        beq end
        lda sct
        clc
        adc il
        cmp nsec
        bcc :+
        sbc nsec
:       sta sct
        dec left
        bne sector
        beq track
end:    lda MOTOR                       ; motor and lamp off
        .ifdef D1551
        and #$fb
        ora #$08
        .else
        and #$f3
        .endif
        sta MOTOR
:       jmp :-
; ---- 10 milliseconds times X
wait:   .ifdef D1551                    ; twice the clock
        ldy #16
        .else
        ldy #8
        .endif
@a:     lda #249
        sec
@b:     sbc #1
        bne @b
        dey
        bne @a
        dex
        bne wait
        rts
; ---- move the head from trk to want, set the bit rate
seek:   lda trk
        cmp want
        beq @there
        lda #1
        bcc @up
        dec trk
        lda #$ff
        bne @go
@up:    inc trk
@go:    sta t
        jsr half
        jsr half
        jmp seek
@there: ldx #3
        lda trk
:       cmp zone-1,x
        bcs :+
        dex
        bne :-
:       lda sects,x
        sta nsec
        lda steps,x
        sta il
        lda MOTOR
        and #$9f
        ora rate,x
        sta MOTOR
        ldx #2
        jmp wait
half:   lda MOTOR
        clc
        adc t
        and #3
        sta hi
        lda MOTOR
        and #$fc
        ora hi
        sta MOTOR
        ldx #1
        jmp wait
zone:   .byte 18,25,31
sects:  .byte 21,19,18,17
steps:  .byte IL21,IL19,IL18,IL17
rate:   .byte $60,$40,$20,$00
; ---- wait for a sync mark
sync:   lda #0
        sta t
        ldy #0
        .ifdef D1551
:       bit $4002
        bvc :+
        .else
:       bit MOTOR
        bpl :+
        .endif
        iny
        bne :-
        dec t
        bne :-
:       lda DISK
        .ifndef D1551
        clv
        .endif
        rts
; ---- read sector sec into BUF; carry set: failed
read:   lda #90                         ; header marks to look at before giving up
        sta sum
rnext:  dec sum
        beq rbad
        jsr sync
        ldy #0
:       NEXT
        sta g,y
        iny
        cpy #5
        bne :-
        lda g
        cmp #$52                        ; the start of a header
        bne rnext
        jsr dec5
        lda d+2
        cmp sct
        bne rnext
        lda d+3
        cmp trk
        beq rfound
        sta trk                         ; on the wrong track: go to the right one
        jsr seek
        jmp rnext
rbad:   sec
        rts
rfound: jsr sync
        ldy #0
:       NEXT
        sta GCR,y
        iny
        bne :-
:       NEXT
        sta GCR+256,y
        iny
        cpy #69
        bne :-
        lda GCR
        cmp #$55                        ; the start of a data block
        bne rbad
        lda #<GCR
        sta src
        lda #>GCR
        sta src+1
        lda #0
        sta sum
        ldx #$ff
rgrp:     stx hi
        jsr five
        ldx hi
        ldy #0
:       lda d,y
        sta BUF,x                       ; the first byte is the mark 7: its place is filled by the last one later
        inx
        iny
        cpy #4
        bne :-
        cpx #$ff
        bne rgrp
        jsr five
        lda d
        sta BUF+$ff
        ldy #0
        tya
:       eor BUF,y
        iny
        bne :-
        cmp d+1
        bne rbad
        clc
        rts
five:   ldy #4
:       lda (src),y
        sta g,y
        dey
        bpl :-
        lda src
        clc
        adc #5
        sta src
        bcc dec5
        inc src+1
; ---- 5 bytes from the disk -> 4 bytes
dec5:   lda g
        lsr
        lsr
        lsr
        tax
        lda hin,x
        sta d
        lda g+1
        sta t
        lda g
        asl t
        rol
        asl t
        rol
        and #31
        tax
        lda lon,x
        ora d
        sta d
        lda g+1
        lsr
        and #31
        tax
        lda hin,x
        sta d+1
        lda g+1
        lsr
        lda g+2
        ror
        lsr
        lsr
        lsr
        tax
        lda lon,x
        ora d+1
        sta d+1
        lda g+3
        asl
        lda g+2
        rol
        and #31
        tax
        lda hin,x
        sta d+2
        lda g+3
        lsr
        lsr
        and #31
        tax
        lda lon,x
        ora d+2
        sta d+2
        lda g+4
        sta t
        lda g+3
        asl t
        rol
        asl t
        rol
        asl t
        rol
        and #31
        tax
        lda hin,x
        sta d+3
        lda g+4
        and #31
        tax
        lda lon,x
        ora d+3
        sta d+3
        rts
; ---- BUF to the computer
        .ifdef D1551
send:   ldy #0
s51:    lda BUF,y
:       bit $4002
        bpl :-
        sta $4000
ack1:   lda #$08
        sta $4002
        iny
        lda BUF,y
:       bit $4002
        bmi :-
        sta $4000
ack0:   lda #$00
        sta $4002
        iny
        bne s51
        rts
        .else
send:   ldy #0
        sty $1800                       ; ready
@l:     lda BUF,y
        lsr
        lsr
        lsr
        lsr
        sta hi
        lda BUF,y
        and #15
        tax
        lda p0,x
:       bit $1800
        bpl :-
        sta $1800
        lda p1,x
:       bit $1800
        bmi :-
        sta $1800
        ldx hi
        lda p0,x
:       bit $1800
        bpl :-
        sta $1800
        lda p1,x
:       bit $1800
        bmi :-
        sta $1800
        iny
        bne @l
        lda #$18                        ; the last bits stay until ATN falls once more
:       bit $1800
        bpl :-
        sta $1800
        lda #$08
:       bit $1800
        bmi :-
        sta $1800
        rts
p0:     .repeat 16, I                   ; the lower two bits: a line is pulled low for a 0
        .byte $10 | ((I & 2) ^ 2) | (((I & 1) ^ 1) << 3)
        .endrepeat
p1:     .repeat 16, I
        .byte (((I & 8) ^ 8) >> 2) | (((I & 4) ^ 4) << 1)
        .endrepeat
        .endif
hin:    .byte 0,0,0,0,0,0,0,0, 0,$80,$00,$10,0,$c0,$40,$50, 0,0,$20,$30,0,$f0,$60,$70, 0,$90,$a0,$b0,0,$d0,$e0,0
lon:    .byte 0,0,0,0,0,0,0,0, 0,$8,$0,$1,0,$c,$4,$5, 0,0,$2,$3,0,$f,$6,$7, 0,$9,$a,$b,0,$d,$e,0
        .assert * <= $0800, error, "drive program too long"
