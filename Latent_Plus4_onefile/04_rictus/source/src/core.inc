; RICTUS: names shared by all sources
N       = 160                   ; lines of the window
O       = 256-N                 ; tables per line are counted up to 255
Y0      = 20                    ; raster line of the first one
PIC     = $2000                 ; picture: bitmap; colour maps at $4000 and $4800
SUB     = $0300                 ; per line, from O on: $FF1F; bit 7: two lines before new colours
E14     = $0400                 ; $FF14 for that line; low bits: 6 a new row, 2 only the lower half
X07     = $0500                 ; $FF07: the sideways shift
DBG     = $0340                 ; debug block, in the gap below O: "DBG!", frame, late frames, last line of the preparation
        .globalzp fr, pa, pb, px, pan, cur, lim, sr, tm, ln, sp, tp, mc, smon, smleft, smnext, tw1, tw2, tw3, twp, gb
        .globalzp st, sth, srep
        .global smb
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
