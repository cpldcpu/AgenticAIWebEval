; SLIVER: addresses and names shared by all sources
COLOUR   = $0800                ; attributes of the cells
SCREEN   = $0c00
CH       = $2000                ; three sets of 256 characters, one per band of 64 lines; column by column
ROWS     = 21                   ; 20 rows of picture, 1 of text
EDGES    = $4000                ; x of every edge on every line, one page per edge, up to 18
SQ       = $5200                ; tables for multiplication, 2 KB
PT       = $3c00                ; 3 pages, one per band: x -> column pointer low, +128 high; the line 0-159 is the index
MV       = $3800                ; pages 1-3: a colour in the pixels from x on, +128: before x
VS       = $0200                ; the vertices, see b_vec.s
BUFA     = $5a00                ; a part that is on show
BUFB     = $6b00                ; and the next one
        .globalzp fr, evec, busy, par
        .global depack, waitfr, irqexit, font, bands, clear, seteff, nothing, textout
BAR = 80                        ; frames
OPEN = 4                        ; bars before the show, for the opening picture
BEAT = 20
.macro WAIT n                   ; until frame n of the show
        lda #<(n)
        ldx #>(n)
        jsr waitfr
.endmacro
.macro AT bar, beat
        WAIT ((bar)+OPEN)*BAR+(beat)*BEAT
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
.macro BANDS ad
        lda #<(ad)
        ldx #>(ad)
        jsr bands
.endmacro
.macro TEXT ad
        lda #<(ad)
        ldx #>(ad)
        jsr textout
.endmacro
