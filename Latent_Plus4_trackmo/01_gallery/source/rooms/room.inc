; What all rooms share: the resident part's addresses, bar numbers, macros
        .include "res.inc"
        .include "bars.inc"
DBG     = $0340                         ; 6: late frames, 7: line of the last late one, 9, 10: line where the preparation ended
.macro WASTE n
        .if (n) = 0
        .elseif (n) .mod 2
        bit $24
        .repeat ((n)-3)/2
        nop
        .endrepeat
        .else
        .repeat (n)/2
        nop
        .endrepeat
        .endif
.endmacro
.macro SETW adr, val
        lda #<(val)
        sta adr
        lda #>(val)
        sta adr+1
.endmacro
.macro SYNC base, lead                  ; steady beam position, then lead cycles
        .local skip
        lda $ff1e
        sec
        sbc #base
        lsr
        lsr
        and #15
        sta skip+1
skip:   bpl skip+2
        .res 14, $c9
        .byte $c5, $ea
        WASTE lead
.endmacro
.macro SAVE
        pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
.endmacro
.macro LEAVE
        pla
        tay
        pla
        tax
        pla
        rti
.endmacro
.macro STAMP                            ; where the beam is when the frame's work is done
        lda $ff1d
        sta DBG+9
        lda $ff1c
        and #1
        sta DBG+10
.endmacro
