; RICTUS: the twisting column's lines and colours, at the places where the TED wants them
        .segment "T0"
        .incbin "../gen/tw.bin", 0, 320
        .segment "T1"
        .incbin "../gen/tw.bin", 320, 320
        .segment "T2"
        .incbin "../gen/tw.bin", 640, 320
        .segment "T3"
        .incbin "../gen/tw.bin", 960, 320
        .segment "M0"
        .incbin "../gen/tw_a.bin"
        .segment "M1"
        .incbin "../gen/tw_c.bin"
