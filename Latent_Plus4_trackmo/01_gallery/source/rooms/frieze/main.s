PART    = 0
        .include "frieze_c.inc"
        .include "roll.inc"
ENDBAR  = E_DRUM
        .segment "MEM"
        .incbin "frieze_mem.bin"
