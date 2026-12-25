PART    = 1
        .include "portrait_c.inc"
        .include "roll.inc"
ENDBAR  = E_FLIP
        .segment "MEM"
        .incbin "portrait_mem.bin"
