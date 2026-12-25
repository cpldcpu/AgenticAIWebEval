; PILOT TONE, a demo for the original ZX Spectrum 128 by Latent. The stripes of a loading tape leave the border and become the material of everything.
; Line engine: one screen holds one colour, the other screen the other one; on every line the program chooses a screen and a border colour.
; Live: all solids, the tunnel and the hills are calculated for every picture (engine.asm, live.asm, tower.asm).
; Bank 2: engine, tables, buffer CB. Bank 5: screen, SB, music. Bank 4: scenes. Banks 0, 3: films. Bank 1: recorded music. Bank 7: second screen
PAGING  EQU $3FFD               ; $7FFD without delay
LINE0   EQU 14362               ; the first cycle in which the video chip can stop the CPU, counted from the interrupt
CB      EQU $A000               ; 32 columns x 128 lines
SB      EQU $6000
TROWS   EQU $5B00               ; the rows of the tower, copied here from bank 4
TLEFT   EQU $5F                 ; its edges
        INCLUDE "wait.asm"
        INCLUDE "tables.inc"
        ORG $8000
        INCLUDE "seq.asm"
        INCLUDE "engine.asm"
        INCLUDE "tower.asm"
        ALIGN 256
ranges: DS 256
pts:    DS 80
        ASSERT $ <= CB - 2
        ORG $BFBF
        jp irq
        ORG $7000
        INCLUDE "music.asm"
        ASSERT $ <= $7FF0
        SLOT 3
        PAGE 4
        INCLUDE "live.asm"
