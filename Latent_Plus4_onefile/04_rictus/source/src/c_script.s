; RICTUS: the show. The interrupt follows a list of cues, mostly one per bar of the music; the main program unpacks the next picture meanwhile.
        .include "core.inc"
        .export script, step, cuen
        .importzp m14, rg, kvec, pvec
        .import ktw, ptw, a_lo, a_hi, b_hi, b_mid, b_msk, x_hi, x_msk, waitfr, kpic, prep, depack
        .zeropage
cup:    .res 2                  ; the cues
cuen:   .res 1                  ; number of the cue on show, from 1
cf:     .res 1                  ; frames left
mode:   .res 1                  ; bit 0: exact size, bit 1: the column
zp0:    .res 2                  ; curve for the size, or the number of the A curve
zph:    .res 1
zln:    .res 1
zb:     .res 1
op0:    .res 2                  ; curve for the height, or the column's angle
oph:    .res 1
oln:    .res 1
ob:     .res 1
bid:    .res 1                  ; wave
bph:    .res 1
vb:     .res 1
xid:    .res 1                  ; sideways
vx:     .res 1
xph:    .res 1
km:     .res 1                  ; kernel in use
zcu:    .res 1
want:   .res 1
        .code
script: lda #160
        sta rg
        lda #$ff
        sta km
        lda #<CUES
        sta cup
        lda #>CUES
        sta cup+1
        lda #1
        sta cf
        jsr step
        cli
; the pictures: from which cue on there is time for them
        ldx #0
@l:     stx want
        lda w_cue,x
        beq *
:       cmp cuen
        bcs :-
        lda w_col,x             ; colours for the next column
        bmi :+
        tay
        lda col_o,y
        tay
        jsr colour
:
        ldx want
        lda w_lo,x
        ldy w_hi,x
        beq @n
        pha
        tya
        tax
        pla
        jsr depack
@n:     inc $0349               ; debug: pictures ready, and when
        lda fr
        sta $034a
        lda fr+1
        sta $034b
        ldx want
        inx
        bne @l
colour: ldx #0
:       lda COLS,y
        sta $5000,x
        lda COLS+160,y
        sta $5400,x
        iny
        inx
        cpx #40
        bne :-
        rts
; one frame of the cues
step:   dec cf
        beq :+
        jmp @run
:        ldy #0
        lda (cup),y
        bne :+
        iny                     ; 0: on from the address that follows
        lda (cup),y
        pha
        iny
        lda (cup),y
        sta cup+1
        pla
        sta cup
        ldy #0
        lda (cup),y
:       sta cf
        inc cuen
        iny
        lda (cup),y
        sta mode
        iny
        lda (cup),y
        tax
        lda c_lo,x
        sta zp0
        lda c_hi,x
        sta zp0+1
        lda c_len,x
        sta zln
        iny
        lda (cup),y
        sta zb
        iny
        lda (cup),y
        tax
        lda c_lo,x
        sta op0
        lda c_hi,x
        sta op0+1
        lda c_len,x
        sta oln
        iny
        lda (cup),y
        sta ob
        iny
        lda (cup),y
        sta bid
        iny
        lda (cup),y
        sta vb
        iny
        lda (cup),y
        sta xid
        iny
        lda (cup),y
        sta vx
        lda cup
        clc
        adc #10
        sta cup
        bcc :+
        inc cup+1
:       lda #0
        sta zph
        sta oph
        lda mode
        lsr
        cmp km
        beq @run
        sta km
        tax
        lda kv_lo,x
        sta kvec
        lda kv_hi,x
        sta kvec+1
        lda pv_lo,x
        sta pvec
        lda pv_hi,x
        sta pvec+1
        lda mv,x
        sta m14
        lda #$08
        sta $08                 ; the column's preparation changes it
        txa
        bne @run
        lda PIC+$2800+$400+1000 ; the picture's shared colour
        sta $ff16
@run:   ldy zph
        lda (zp0),y
        clc
        adc zb
        sta zcu
        iny
        cpy zln
        bcc :+
        ldy #0
:       sty zph
        ldy oph
        lda (op0),y
        clc
        adc ob
        iny
        cpy oln
        bcc :+
        ldy #0
:       sty oph
        tay
        lda mode
        lsr
        lda zcu
        bcc @wave
        and #15                 ; exact: size n/160; a coarse curve and a fine one
        tax
        lda b_hi,x
        sta pb+1
        lda #0
        sta pb
        tya
        clc                     ; minus middle, minus 1
        sbc #8
        sta pan
        lda zcu
        lsr
        lsr
        lsr
        lsr
        bpl @a
@wave:  ldx bid
        lda b_hi,x
        sta pb+1
        tya
        clc
        sbc b_mid,x
        sta pan
        lda bph
        clc
        adc vb
        sta bph
        and b_msk,x
        sta pb
        lda zcu
@a:     tax
        lda a_lo,x
        sta pa
        lda a_hi,x
        sta pa+1
        ldx xid
        lda x_hi,x
        sta px+1
        lda xph
        clc
        adc vx
        sta xph
        and x_msk,x
        sta px
        rts
kv_lo:  .byte <kpic,<ktw
kv_hi:  .byte >kpic,>ktw
pv_lo:  .byte <prep,<ptw
pv_hi:  .byte >prep,>ptw
mv:     .byte $40,$50
col_o:  .byte 0,40,80,120
        .segment "MOVES"
        .include "../gen/show.inc"
        .segment "POOLR"
COLS:   .incbin "../gen/tw_cols.bin"
.macro PACK name, seg
        .segment seg
        .incbin .concat("../gen/", name, ".exo")
        .ident(.concat("X_", name)):
.endmacro
        PACK "tw2_0", "POOLR"
        PACK "tw2_1", "POOLR"
        PACK "tw2_2", "POOLR"
        PACK "tw2_3", "POOLR"
        PACK "tw2_4", "POOLR"
        PACK "title", "POOL"
        PACK "weep", "POOL1"
        PACK "rage", "POOL2"
        PACK "latent", "POOL1"
        .segment "PICT"
        .incbin "../gen/grin.bin"
