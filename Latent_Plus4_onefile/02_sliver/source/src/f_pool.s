; SLIVER: the packed parts and pictures in the order of the show. Each is unpacked from its end towards its start.
.macro PACKED name
        .export .ident(.concat("e_", name))
        .incbin .concat("../gen/", name, ".exo")
.ident(.concat("e_", name)):
.endmacro
        .segment "GAP"          ; the first two are unpacked before the second buffer is needed up to here
        .incbin "../gen/tiger.bin"      ; $2000: the opening picture as it is
        .res $a00
        .incbin "../gen/tiger_c.bin", 0, 100
        .res 28
        .incbin "../gen/tiger_c.bin", 100, 100
        .res $7690-$6ae4
        PACKED "title"
        PACKED "sheet"
        .segment "POOL"
        PACKED "cube"
        PACKED "morph"
        PACKED "board"
        PACKED "gem"
        PACKED "rings"
        PACKED "glass"
        PACKED "ribbon"
        PACKED "star"
        PACKED "let0"
        PACKED "let1"
        PACKED "let2"
        PACKED "let3"
        PACKED "let4"
        PACKED "let5"
        PACKED "logo"
        PACKED "last"
