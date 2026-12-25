; A small boot ROM for the emulated Plus/4, in place of Commodore's BASIC and KERNAL, which may not be passed on.
; It leaves the TED as the original does before RUN, waits until the emulator has put a program into memory,
; and calls its SYS address. There is almost nothing to call in here: a demo that uses ROM routines or the ROM's character set does not work.
; The mailbox at $02FD: $A5 = start, then the address.
        .segment "ROM"
reset:  sei
        cld
        ldx #$ff
        txs
        lda #$0f                ; the CPU's port: motor off, serial lines released
        sta $00
        lda #$08
        sta $01
        sta $ff3e               ; ROM on
        lda #0
        sta $02fd
        tax
wipe:   sta $02,x               ; zero page; X runs to $FD
        inx
        cpx #$fe
        bne wipe
        tax
clear:  lda #0
        sta $0800,x
        sta $0900,x
        sta $0a00,x
        sta $0ae8,x
        lda #$20
        sta $0c00,x
        sta $0d00,x
        sta $0e00,x
        sta $0ee8,x
        inx
        bne clear
        ldx #$19
regs:   lda ted,x
        sta $ff00,x
        dex
        bpl regs
        sta $ff09
        cli
wait:   lda $02fd
        cmp #$a5
        bne wait
        lda #0
        sta $02fd
        jsr go
halt:   jmp halt                ; the program returned
go:     jmp ($02fe)
irq:    pha
        lda $ff09
        sta $ff09
        pla
nmi:    rti
ted:    .byte $f1,$39,$00,$00,$00,$00,$1b,$08,$ff,$00,$02,$a1,$00,$00,$00,$00
        .byte $00,$00,$04,$d0,$08,$f1,$5b,$75,$77,$ee
; ---- four KERNAL calls, only to send commands to a disk drive: the emulator listens at $FDE0 and $FDE1 and passes them on
listen: sta $fde2
        rts
ciout:  sta $fde0
        rts
unlsn:  sta $fde1
second: rts
        .segment "CALLS"
        jmp second                      ; $FF93
        .res $ffa8-$ff96
        jmp ciout                       ; $FFA8
        .res $ffae-$ffab
        jmp unlsn                       ; $FFAE
        jmp listen                      ; $FFB1
        .segment "VECTORS"
        .word nmi, reset, irq
