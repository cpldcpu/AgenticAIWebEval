; RIPTIDE: the packed parts. Each is unpacked from its end towards its start.
        .include "core.inc"
.macro PACKED name
        .export .ident(.concat("e_", name))
        .incbin .concat("../gen/", name, ".exo")
.ident(.concat("e_", name)):
.endmacro
        .segment "GAP"
        .incbin "../gen/dragon.bin"     ; $2000: the first picture as it is
        .res $800
        .incbin "../gen/dragon_c.bin"
        .export low_from, low_len, e_mirror
        .segment "LOWSRC"               ; moves to $0600 at the start: this place is needed
low_from: .incbin "../gen/mirror.exo"
low_m:  .incbin "../gen/wa.exo"
low_a:  .incbin "../gen/wb.exo"
low_b:  .incbin "../gen/twist.exo"
low_len = * - low_from
        .export e_wa, e_wb, e_twist
e_mirror = LOWPACK + (low_m - low_from)
e_wa    = LOWPACK + (low_a - low_from)
e_wb    = LOWPACK + (low_b - low_from)
e_twist = LOWPACK + low_len
        .assert low_len <= $a00, lderror, "low memory"
        .segment "EARLY"                ; the gap between the picture's program and its waves: gone after the first map
        PACKED "water"
        PACKED "tunnel"
        .segment "POOL"
        PACKED "pic"
        PACKED "planes"
        PACKED "pearl"
        PACKED "whirl"
        PACKED "last"
        PACKED "tower"
        PACKED "roto"
