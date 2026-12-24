; KELVIN: the show, one part after the other
        .include "core.inc"
        .export script, rodeff, rodstep
        .import light, reveal, plateon, plateoff, heatset, heatwave, rodinit, rodmove, rodcalc, rodtest, rodsw, swf, rfr
        .importzp lpos, lspd, lfade, lnum, revp, revm, revd, nw, hnum, hmax, rspd, rampn, rheat, rlim
        .import e_rod, e_shaft, e_shaftd, e_dragon, e_dragond, e_dragone, e_sun, e_sund, e_mould, e_mouldd, e_pour, e_pourn, e_cast, e_castd
        .include "../gen/ice_n.inc"
        .include "../gen/shaft_n.inc"
        .include "../gen/sun_n.inc"
        .include "../gen/mould_n.inc"
        .include "../gen/cast_n.inc"
        .include "../gen/dragon.inc"
        .include "../gen/pour.inc"

        .zeropage
wv:     .res 6                  ; fronts of up to three waves, 0 = none
pf:     .res 1

DRAGEV  = PLATE+2880
POUREV  = $9000
; Parts are unpacked in the background, at these places, while the one before is on show; then a copy is enough.
STBM    = $6000
STDA    = $7e00
.macro COPY from, to, pages, low
        .ifblank low
        lda #0
        .else
        lda #low
        .endif
        sta cf+1
        lda #>(from)
        ldx #>(to)
        ldy #pages
        jsr copy
.endmacro
POURNW  = POUREV+512+pour_levels*128+pour_n*3+pour_levels

.macro PLATEGO cls, spd, fade, quick    ; a plate starts, in the dark
        lda #cls-1
        ldx #<(spd)
        ldy #>(spd)
        jsr plateset
        lda #fade
        sta lfade
        lda #quick
        sta revd
        EFFECT plateeff
        jsr plateon
.endmacro
.macro SPEED spd
        lda #<(spd)
        sta lspd
        lda #>(spd)
        sta lspd+1
.endmacro
.macro SPARKAT k               ; a wave of heat that is in the mouth k * 2 bars before bar 45
        WAIT 45*BAR-204-(k)*2*BAR
        jsr spark
.endmacro
.macro OUT                      ; the cells go out, then the screen is free
        jsr goout
.endmacro

        .code
script: PLATEGO ice_cls, $100, 0, 1     ; 3 K: the crystals grow
        TEMP 3
        CAP t_latent
        AT 2, 0
        CAP t_space
        AT 5, 0
        TEMP 273
        CAP t_ice
        AT 8, 2
        SPEED $280
        AT 9, 2
        OUT

        DEPACK e_rod            ; the bar
        jsr rodinit
        jsr rodtest
        SPEED 0
        lda #0
        sta rspd+1
        lda #$c0
        sta rspd
        lda #<-7
        sta rheat
        TEMP 293
        CAP t_steel
        AT 10, 0
        lda swf
        bne :+
        EFFECT rodeff
        jmp :++
:       lda fr
        sta rfr
        EFFECT rodsw
:
        AT 12, 0
        inc rampn
        AT 14, 0
        lda #1
        sta rodup
        TEMP 798
        CAP t_draper
        AT 16, 0
        inc rampn
        AT 17, 2
        TEMP 1500
        CAP t_forge
        AT 18, 0
        inc rampn
        lda swf
        bne :+                  ; there the slices are
        DEPACK e_shaftd
:
        lda swf
        beq :+
        WAIT 21*BAR-28          ; more to unpack: the bar goes earlier
        lda #2
        sta rodup
        AT 21, 0
        CAP t_none
        jmp @glow
:       AT 21, 0
        lda #$ff
        sta rodup
        CAP t_none
        WAIT 21*BAR+12
        lda #2
        sta rodup
        WAIT 21*BAR+36
@glow:  ldx #0                  ; the screen itself starts to glow while the furnace is unpacked
        lda #1
        jsr glowing

        lda swf
        beq :+
        DEPACK e_shaftd
:       COPY $4540, PLATE, 18, $40      ; the furnace
        DEPACK e_shaft
        TEMP 2500
        CAP t_shaft
        AT 22, 0
        jsr whitehue
        PLATEGO shaft_cls, 683, 0, 6     ; one ball of fire every two beats
        lda #179                ; it is here on the beat
        sta lpos+1
        AT 26, 0
        CAP t_shaft2
        DEPACK e_dragond
        DEPACK e_dragon
        AT 30, 0
        SPEED 1365
        AT 33, 0
        CAP t_none
        AT 33, 2                ; and cools down again
        ldx #11
        lda #$ff
        jsr glowing

        COPY $5140, BMP1, 30, $40
        COPY $6f40, PLATE, 12, $40
        DEPACK e_dragone
        jsr glowend
        ldx #0
:       lda PLATE,x
        sta COLOUR,x
        lda PLATE+$100,x
        sta COLOUR+$100,x
        lda PLATE+$200,x
        sta COLOUR+$200,x
        inx
        bne :-
:       lda PLATE+$300,x
        sta COLOUR+$300,x
        inx
        cpx #192
        bne :-
        lda #dragon_levels
        sta hnum
        lda #dragon_phases
        sta hmax
        lda #0
        sta nw+1
        lda #<dragon_n
        sta z2
        lda #>dragon_n
        sta z3
        lda #<DRAGEV
        ldx #>DRAGEV
        jsr heatset
        AT 34, 0
        TEMP 4000
        CAP t_dragon
        lda #0
        ldx #5
:       sta wv,x
        dex
        bpl :-
        lda #3
        sta revd
        EFFECT dragoneff
        jsr plateon
        SPARKAT 3
        CAP t_dragon2
        SPARKAT 2
        DEPACK e_sund
        SPARKAT 1
        DEPACK e_sun
        SPARKAT 0
        CAP t_none
        AT 45, 0
        TEMP 5772               ; and out of its mouth: the sun
        jsr white
        COPY STBM, BMP1, 30
        COPY STDA, PLATE, 18
        CAP t_sun
        jsr whitehue
        PLATEGO sun_cls, $300, 0, 3
        AT 51, 0
        CAP t_sun2
        SPEED $400
        lda fr
        sta beat
        inc pulse
        DEPACK e_mouldd
        DEPACK e_mould
        DEPACK e_pour
        AT 56, 0
        TEMP 293
        CAP t_none
        AT 56, 2
        dec pulse
        ldx #11
        lda #$ff
        jsr glowing

        COPY STBM, BMP1, 30     ; the mould
        COPY STDA, PLATE, 18
        jsr glowend
        AT 57, 0
        CAP t_mould
        PLATEGO mould_cls, $100, 0, 3
        DEPACK e_pourn
        lda #pour_levels
        sta hnum
        lda #pour_phases
        sta hmax
        lda #<pour_n
        sta z2
        lda #>pour_n
        sta z3
        lda #<POUREV
        ldx #>POUREV
        sei
        jsr heatset
        cli
        lda #<POURNW
        sta nw
        lda #>POURNW
        sta nw+1
        AT 60, 0
        EFFECT toangle
        AT 61, 0
        TEMP 1337
        CAP t_gold
        lda #0
        ldx #5
:       sta wv,x
        dex
        bpl :-
        inc wv
        EFFECT poureff
        DEPACK e_castd
        DEPACK e_cast
        AT 69, 0
        jsr white
        COPY STBM, BMP1, 30
        COPY STDA, PLATE, 18
        TEMP 293
        jsr whitehue
        PLATEGO cast_cls, $200, 0, 3
        CAP t_c1
        AT 73, 0
        CAP t_c2
        AT 76, 0
        CAP t_c3
        AT 79, 0
        CAP t_c4
        AT 82, 0
        CAP t_c5
        AT 85, 0
        CAP t_c6
        AT 88, 0
        TEMP 3
        CAP t_c7
end:    jmp end

plateset: sta lnum
        stx lspd
        sty lspd+1
        lda #0
        sta lpos
        sta lpos+1
        jsr light
        jmp light
copy:   sta cf+2                ; Y pages from page A to page X
        stx ct+2
        ldx #0
        stx ct+1
cf:     lda $ff00,x
ct:     sta $ff00,x
        inx
        bne cf
        inc cf+2
        inc ct+2
        dey
        bne cf
        rts
goout:  lda #4
        sta revd
        jsr plateoff
:       lda revp
        bne :-
dark:   EFFECT nothing
        lda #0
        jmp hueconst
white:  EFFECT nothing
        lda #$77
        jsr matfill
        lda #$11
        jmp hueconst

whitehue:                       ; every colour but black is white: what the flash leaves
        ldx #0
@l:     .repeat 4, I
        lda P_HU+I*240,x
        jsr @w
        sta HUES+I*240,x
        .endrepeat
        inx
        cpx #240
        bne @l
        rts
@w:     ldy #0
        cmp #$10
        bcc :+
        ldy #$10
:       and #$0f
        beq :+
        iny
:       tya
        rts
pulse:  .byte 0
beat:   .byte 0
plateeff:
        lda pulse               ; the sun beats with the drum
        beq @p
        ldy #0
        lda fr                  ; 24 frames, from the start of the show
        sec
        sbc beat
        cmp #24
        bcc :+
        lda fr
        sta beat
        lda #0
:       cmp #13
        bcc :+
        iny
:       sty lfade
@p:
        jsr light
        jmp reveal
rodup:  .byte 0
rodeff: lda fr
        sta rfr
        jsr rodstep
        jmp rodcalc
rodstep: lda rodup
        cmp #2
        beq @away
        lda rfr
        and #3
        bne @go
        lda rodup               ; 0: it comes into view, 1: it gets hotter, 2: it goes
        cmp #2
        beq @go
        cmp #1
        bne @view
        lda rfr
        and #31
        bne @go
        lda rheat
        cmp #6
        beq @go
        inc rheat
        jmp @go
@view:  lda rlim
        cmp #24
        beq @go
        inc rlim
@go:    jmp rodmove
@away:  lda rlim
        beq @go
        dec rlim
        jmp rodmove

toangle: lda lpos+1             ; on to the light that stays during the pour
        cmp #176
        bne :+
        lda #0
        sta lspd+1
        lda #1
        sta lfade
:       jmp plateeff

spark:  ldx #4                  ; a new wave of heat in the first free place
:       lda wv,x
        ora wv+1,x
        beq :+
        dex
        dex
        bpl :-
        rts
:       lda #1
        sta wv,x
        rts
dragoneff:
        jsr reveal
wave3:  ldx #4
@l:     stx pf
        lda wv,x
        ora wv+1,x
        beq @n
        lda wv,x
        pha
        lda wv+1,x
        tay
        inc wv,x
        bne :+
        inc wv+1,x
:       pla
        cpy #2                  ; over
        bne @go
        lda #0
        sta wv,x
        sta wv+1,x
        beq @n
@go:    sta z0
        tya
        tax
        lda z0
        jsr heatwave
@n:     ldx pf
        dex
        dex
        bpl @l
        rts
poureff: lda pfr                ; five phases in eight frames
        clc
        adc #160
        sta pfr
        bcc :+
        jmp wave3
:       rts
pfr:    .byte 0

; the glow: all cells in one colour, which hides what happens in the bitmap
        .segment "CODE2"
glowing: stx gl                 ; from step X, by A
        sta gd
        lda #0
        sta gt
        sta gldone
        EFFECT gloweff
        rts
glowend: lda gl                 ; wait until the black step is really painted
        bne glowend
@w:     lda gldone
        beq @w
        EFFECT nothing
        rts
gl:     .byte 0
gd:     .byte 0
gt:     .byte 0
gldone: .byte 0
gloweff: dec gt
        bmi :+
        rts
:       lda #3
        sta gt
        ldx gl
        lda glum,x
        jsr matfill
        ldx gl
        lda ghue,x
        jsr hueconst
        lda gl
        bne @n
        inc gldone
@n:     lda gl
        clc
        adc gd
        bmi :+
        cmp #12
        bcs :+
        sta gl
:       rts
glum:   .byte $00,$00,$11,$22,$33,$33,$44,$55,$66,$77,$77,$77
ghue:   .byte $00,$22,$22,$22,$22,$88,$88,$88,$99,$99,$77,$11

        .rodata
        .charmap 32, 0
        .repeat 26, I
        .charmap 65+I, 1+I
        .endrepeat
        .repeat 10, I
        .charmap 48+I, 27+I
        .endrepeat
        .charmap 46, 37
        .charmap 44, 38
        .charmap 39, 39
        .charmap 45, 40
        .charmap 47, 41
        .charmap 58, 42
        .charmap 33, 43
        .charmap 43, 44
t_none:  .byte $ff
t_latent: .byte " LATENT", $ff
t_kelvin: .byte " KELVIN", $ff
t_space: .byte " EMPTY SPACE", $ff
t_ice:   .byte " WATER FREEZES", $ff
t_steel: .byte " STEEL, ROOM TEMPERATURE", $ff
t_draper: .byte " IT STARTS TO GLOW", $ff
t_forge: .byte " READY FOR THE HAMMER", $ff
t_shaft: .byte " BLAST FURNACE", $ff
t_shaft2: .byte " DO NOT STAND HERE", $ff
t_dragon: .byte " DRAGON, ESTIMATED", $ff
t_dragon2: .byte " SOMETHING IT ATE", $ff
t_sun:   .byte " THE SUN", $ff
t_sun2:  .byte " THE COOL PART OF IT", $ff
t_mould: .byte " STEEL AGAIN, WITH GROOVES", $ff
t_gold:  .byte " GOLD MELTS", $ff
t_c1:    .byte " KELVIN, FOR THE PLUS/4", $ff
t_c2:    .byte " BY LATENT, 2026", $ff
t_c3:    .byte " CODE, MUSIC: CLAUDE OPUS 5.6", $ff
t_c4:    .byte " DRAGON, FURNACE: GPT IMAGE", $ff
t_c5:    .byte " THANKS TO ISTVAN VARGA", $ff
t_c6:    .byte " AND MAGNUS LIND", $ff
t_c7:    .byte " AND BACK TO EMPTY SPACE", $ff
