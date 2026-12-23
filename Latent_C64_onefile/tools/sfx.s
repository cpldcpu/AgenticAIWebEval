; Self-extracting stub: moves the packed data to the top of RAM, unpacks it to $0801 and jumps to ENTRY.
; At ENTRY: interrupts off, $01 = $37, stack empty. The depacker runs in the stack page.
        .import __DEPACK_LOAD__, __DEPACK_SIZE__, __DATA_LOAD__, __DATA_SIZE__
DEPACK_FLASH = 1

        .zeropage
src:    .res 2
dst:    .res 2
mptr:   .res 2
cnt:    .res 2
off:    .res 2
bits:   .res 1

DATAEND = __DATA_LOAD__ + __DATA_SIZE__
PAGES   = (__DATA_SIZE__ + 255) / 256

        .segment "STUB"
        .word next
        .word 2026
        .byte $9e, "2061", 0
next:   .word 0
        sei
        lda #$34                ; RAM everywhere
        sta $01
        ldx #$ff
        txs
        ldx #<__DEPACK_SIZE__
:       lda __DEPACK_LOAD__-1,x
        sta a:$00ff,x           ; a: = absolute; zero page,X would wrap around
        dex
        bne :-
        lda #<(DATAEND - 256)   ; whole pages, from the top down, ending at $FFFF
        sta src
        lda #>(DATAEND - 256)
        sta src+1
        lda #0
        sta dst
        lda #$ff
        sta dst+1
        ldx #>(PAGES * 256)
        ldy #0
move:   dey
        lda (src),y
        sta (dst),y
        tya
        bne move
        dec src+1
        dec dst+1
        dex
        bne move
        lda #<($10000 - __DATA_SIZE__)
        sta src
        lda #>($10000 - __DATA_SIZE__)
        sta src+1
        lda #$01
        sta dst
        lda #$08
        sta dst+1
        lda #$80
        sta bits
        jmp go

        .segment "DEPACK"
go:     jsr depack
        lda #$37
        sta $01
        jmp ENTRY
        .include "depack.i"
        .assert * <= $1f0, error, "the depacker needs room for the stack"

        .segment "DATA"
        .incbin "packed.dat"
