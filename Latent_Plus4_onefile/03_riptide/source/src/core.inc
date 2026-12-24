; RIPTIDE: addresses and names shared by all sources; the parts in src/ov are assembled on their own and know only this file
fr      = $02                   ; frames since the start of the show
evec    = $04                   ; the effect: called once per frame, may take until the next one
busy    = $06
cut     = $07                   ; rows 0..cut-1 show the effect, the rest water; 40: no water
s       = $08                   ; main program: pointers and scratch
d       = $0a
m       = $0c
cx      = $0e
cy      = $0f
t       = $10
gb      = $11                   ; the packed data, read backwards
wsl     = $14                   ; effect: pointers and scratch
wdl     = $16
wml     = $18
wr      = $1a
wph     = $1b                   ; the water's movement
want    = $1c                   ; where cut goes to
mapped  = $1d                   ; <>0: the effect is generated code with an entry per row
wtext   = $1e                   ; rows of text to show, 0-10
ex      = $20                   ; 16 bytes for the effect on show
; ---- small pictures: 64 x 40 blocks
CBITS   = $2000                 ; bitmap, all $0F; 20 rows
MA      = $4000                 ; colours of the upper and the lower halves of the text rows: 32 cells from column 4
MB      = $4800
STAGE   = $5000                 ; a part, unpacked: colours, places, shades, texture, table of shades
S_HUE   = STAGE
S_IX    = STAGE+$500
S_SH    = STAGE+$f00
S_TEX   = STAGE+$1500
S_LUT   = STAGE+$1400           ; one page
S_HEAD  = STAGE+$1580
SHADES  = $6a00                 ; texture in 8 shades, left and right halves: 16 pages
WAVES   = $7a00                 ; water: 4 pages for 4 depths, a page of foam
CODEAT  = $7f80                 ; generated code, 11.5 KB, right behind the water
LOWPACK = $0600                 ; a packed part that found no other place
MASK    = $0200                 ; the word in the water, 10 x 32 cells
ROWL    = $0348                 ; the generated code of every row
ROWH    = $0371
; ---- pictures over water
PICT    = $2000                 ; bitmap; maps at $4000-$5800; an empty map; shared colours
W07     = $0400                 ; working tables, 4 x 25 pairs of lines: shift, map, two colours
W14     = $0480
W15     = $0500
W16     = $0580
S15     = $6800
S16     = $6864
WA      = $7000                 ; waves: 7 heights x 512
WB      = $9c00
PIC     = $8000                 ; the picture's program
; ---- jump table
J_MUSIC = $1010
J_PLAY  = $1013
J_WATER = $1016
J_OFF   = $1019
f12     = $3f
BAR     = 96                    ; frames: 125 beats per minute
BEAT    = 24
.macro WAIT n                   ; until frame n of the show
        lda #<(n)
        ldx #>(n)
        jsr waitfr
.endmacro
.macro AT bar, beat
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
