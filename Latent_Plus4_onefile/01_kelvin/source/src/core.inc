; KELVIN: addresses and names shared by all sources
COLOUR   = $0800                ; luminances of the cells
HUES     = $0c00                ; their hues
BMP1     = $2000
HUDROW   = 24
FRAMELINE = 204                 ; the first line below the picture
PLATE    = $4000                ; data of the plate on show
P_CL     = PLATE                ; class of every cell
P_HU     = PLATE+960            ; hues of every cell
P_PH     = PLATE+1920           ; when it appears, 1-201
P_PR     = PLATE+2880           ; the two curves of every class, 2 x 256
P_LI     = PLATE+3392           ; 32 steps of 32 curves
P_END    = PLATE+4416

        .globalzp fr, evec, tgt, busy, z0, z1, z2, z3, z4, z5, z6, z7, z8, z9, ivec
        .global depack, waitfr, setcap, irqexit, font, frameirq, nothing, matfill, hueconst, seteff, settemp

BAR = 96                        ; frames
BEAT = 24

.macro WAIT n                   ; until frame n of the show
        lda #<(n)
        ldx #>(n)
        jsr waitfr
.endmacro
.macro AT bar, beat             ; until a beat of the music, counted from 0
        WAIT (bar)*BAR+(beat)*BEAT
.endmacro
.macro EFFECT ad
        lda #<(ad)
        ldx #>(ad)
        jsr seteff
.endmacro
.macro DEPACK en                ; en: the label behind the packed data
        lda #<(en)
        ldx #>(en)
        jsr depack
.endmacro
.macro TEMP kv                  ; the thermometer runs to this value
        lda #<(kv)
        ldx #>(kv)
        jsr settemp
.endmacro
.macro CAP tx
        lda #<(tx)
        ldx #>(tx)
        jsr setcap
.endmacro
