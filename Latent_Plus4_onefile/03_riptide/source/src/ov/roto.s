; RIPTIDE: a rotozoomer in full colour, 56 x 28 blocks, 50 pictures per second. A byte of the map holds two blocks. Nine ready-made tables hold the
; texture as pairs: a texel and its right-hand neighbour, for every direction the neighbour can lie in. So one read gives two blocks. Columns
; are drawn one by one, sorted by the table they need. Only half of the columns' and rows' places are worked out, the others mirror them. Brightness is new in every picture, the hues of every other row.
        .include "../core.inc"
NC      = 28                    ; cells across
C0      = (32-NC)/2
TB      = $80                   ; 9 x 4 pages: pairs of brightness (stored twice), pairs of hues (twice)
NR      = 28                    ; rows
T0      = 6                     ; the first one
PT      = $58                   ; 30 pointers, one per row
LK      = $0400                 ; 4 lists of columns: cell, place in the texture
LC      = $0480
ang     = ex
zm      = ex+1
ux      = ex+2                  ; one block to the right, 8.8
vx      = ex+4
uu      = ex+6
vv      = ex+8
par     = ex+10
vis     = ex+11
tm      = ex+12
u2      = $30                   ; two blocks
v2      = $32
va      = $34                   ; also $35
cnt     = $38                   ; 4 lengths
pg      = $36                   ; also $37
kl      = $3d
kr      = $3c
pt      = $3e
pgs     = $0500
far     = $94                   ; also 95-97
        .macro LINE r, hue
        lda (PT+(r)*2),y
        sta MA+4+((r)+T0)/2*40+(((r)+T0) & 1)*$800+hue,x
        .endmacro
        .code
        jmp init
        jmp draw
init:   ldx #0                  ; the nine tables
        stx va
@n:     ldx va
        lda dirs,x              ; how far away the neighbour is
        sta @ad+1
        sta @ae+1
        txa
        asl
        asl
        clc
        adc #TB
        sta @a+2
        adc #1
        sta @b+2
        adc #1
        sta @c+2
        adc #1
        sta @d+2
        ldx #0
@i:     txa
        clc
@ad:    adc #0
        tay
        lda rlum,x
        asl
        asl
        asl
        asl
        ora rlum,y
@a:     sta $8000,x
@b:     sta $8100,x
        lda rhue,y
        asl
        asl
        asl
        asl
        ora rhue,x
@c:     sta $8200,x
@d:     sta $8300,x
        inx
        bne @i
        inc va
        lda va
        cmp #9
        bne @n
        lda #0
        sta par
        sta tm
        sta tm+1
        lda #40
        sta ang
        rts
@ae     = @ad
dirs:   .byte <(-17),<(-1),<(15), <(-16),0,16, <(-15),1,17      ; (across + 1) * 3 + (down + 1)

; magnitude A * zm / 256 with the sign of X -> A low, Y high
scale:  sta va
        lda #0
        ldy #8
        lsr va
:       bcc :+
        clc
        adc zm
:       ror
        ror va
        dey
        bne :--
        cpx #0
        beq :+
        eor #$ff
        clc
        adc #1
        beq :+
        ldy #$ff
:       rts
cos:    clc
        adc #64
sine:   ldx #0                  ; A: angle -> magnitude, X: negative?
        asl
        bcc :+
        inx
:       lsr
        cmp #64
        bcc :+
        eor #127
        clc
        adc #1
:       tay
        lda qsin,y
        rts

draw:   inc tm
        bne :+
        inc tm+1
:       lda tm                  ; turn: now faster, now slower, now back
        and #3
        bne :+
        ldy tm+1
:       lda tm
        jsr sine
        cpx #0
        bne @b
        lda ang
        clc
        adc #1
        sta ang
        jmp @z
@b:     lda tm
        and #1
        bne @z
        dec ang
@z:     lda tm+1
        lsr
        lda tm
        ror
        clc
        adc tm
        jsr sine
        lsr
        lsr
        cpx #0
        beq :+
        eor #$ff
        clc
        adc #1
:       clc
        adc #168                ; 104-232: 0.4 to 0.9 texels per block
        sta zm
        lda ang
        jsr cos
        jsr scale
        sta ux
        sty ux+1
        lda ang
        jsr sine
        jsr scale
        sta vx
        sty vx+1
        ; rows below the middle; those above mirror them. A step down is (-vx, ux)
        lda vx+1
        cmp #$80
        ror
        sta va+1
        lda vx
        ror
        sta va
        lda #$80
        sec
        sbc va
        sta uu
        lda #0
        sbc va+1
        sta uu+1
        lda ux+1
        cmp #$80
        ror
        sta v2+1
        lda ux
        ror
        sta v2
        clc
        adc #$80
        sta vv
        lda v2+1
        adc #0
        sta vv+1
        .repeat NR/2,I
        lda vv+1
        asl
        asl
        asl
        asl
        clc
        adc uu+1
        sta PT+(NR/2+I)*2
        eor #$ff
        clc
        adc #1
        sta PT+(NR/2-1-I)*2
        .if I < NR/2-1
        lda uu
        sec
        sbc vx
        sta uu
        lda uu+1
        sbc vx+1
        sta uu+1
        lda vv
        clc
        adc ux
        sta vv
        lda vv+1
        adc ux+1
        sta vv+1
        .endif
        .endrepeat
        ; columns right of the middle; those to the left mirror them
        lda v2                  ; half a step
        clc
        adc #$80
        sta uu
        lda v2+1
        adc #0
        sta uu+1
        lda va
        clc
        adc #$80
        sta vv
        lda va+1
        adc #0
        sta vv+1
        lda ux
        asl
        sta u2
        lda ux+1
        rol
        sta u2+1
        lda vx
        asl
        sta v2
        lda vx+1
        rol
        sta v2+1
        ldx #3                  ; four lists, one per table; how far away is the neighbour?
@li:    lda l32,x
        sta cnt,x
        stx va
        txa
        tay
        jsr page
        ldx va
        sta pgs,x
        lsr
        lsr
        and #31
        tay
        ldx va
        lda dirs,y
        sta far,x
        dex
        bpl @li
        lda #16
        sta kr
        lda #15
        sta kl
@c:     lda uu                  ; does the right block lie in the next texel?
        clc
        adc ux
        lda #0
        rol
        tay
        lda vv
        clc
        adc vx
        tya
        rol
        tax                     ; list 0-3: across * 2 + down
        ldy cnt,x
        lda kr
        sta LK,y
        lda kl
        sta LK+1,y
        lda vv+1
        asl
        asl
        asl
        asl
        clc
        adc uu+1
        clc
        adc #$88
        sta LC,y
        clc
        adc far,x
        eor #$ff
        clc
        adc #$11
        sta LC+1,y
        iny
        iny
        sty cnt,x
        lda uu
        clc
        adc u2
        sta uu
        lda uu+1
        adc u2+1
        sta uu+1
        lda vv
        clc
        adc v2
        sta vv
        lda vv+1
        adc v2+1
        sta vv+1
        dec kl
        inc kr
        lda kr
        cmp #16+NC/2
        bne @c
        lda cut                 ; how many rows are above the water?
        sec
        sbc #T0
        bcc @no
        beq @no
        cmp #NR
        bcc :+
        lda #NR
:       sta vis
        ; brightness
        eor #$ff
        clc
        adc #NR+1               ; hidden rows * 5 bytes
        sta va
        asl
        asl
        adc va
        adc #<blum
        sta jl+1
        lda #>blum
        adc #0
        sta jl+2
        ldy #3
        jmp lv
@no:    rts
lumdone: ldy va
nlv:    dey
        bpl lv
        jmp hues
lv:     lda cnt,y
        cmp l32,y
        beq nlv
        sty va
        sta pg+1
        lda l32,y
        sta pg
        lda pgs,y
        .repeat NR,I
        sta PT+1+I*2
        .endrepeat
lk:     ldx pg
        ldy LC,x
        lda LK,x
        tax
jl:     jmp blum
blum:   .repeat NR,I
        LINE NR-1-I, 0
        .endrepeat
        inc pg
        lda pg
        cmp pg+1
        beq :+
        jmp lk
:       jmp lumdone

hues:   lda par                 ; every other row
        eor #1
        sta par
        lda vis                 ; rows of this kind
        clc
        adc #1
        sec
        sbc par
        lsr
        bne :+
        rts
:       eor #$ff
        clc
        adc #NR/2+1
        sta va
        asl
        asl
        adc va
        ldx par
        bne :+
        adc #<bhue0
        sta jh+1
        lda #>bhue0
        jmp :++
:       adc #<bhue1
        sta jh+1
        lda #>bhue1
:       adc #0
        sta jh+2
        ldy #3
        jmp hv
huedone: ldy va
nhv:    dey
        bpl hv
        rts
hv:     lda cnt,y
        cmp l32,y
        beq nhv
        sty va
        sta pg+1
        lda l32,y
        sta pg
        lda pgs,y
        clc
        adc #2
        ldx par
        bne @odd
        .repeat NR/2,I
        sta PT+1+I*4
        .endrepeat
        jmp hk
@odd:   .repeat NR/2,I
        sta PT+3+I*4
        .endrepeat
hk:     ldx pg
        ldy LC,x
        lda LK,x
        tax
jh:     jmp bhue0
bhue0:  .repeat NR/2,I
        LINE NR-2-I*2, $400
        .endrepeat
        jmp hnext
bhue1:  .repeat NR/2,I
        LINE NR-1-I*2, $400
        .endrepeat
hnext:  inc pg
        lda pg
        cmp pg+1
        beq :+
        jmp hk
:       jmp huedone
page:   tya                     ; list Y -> the page of its table: ((across + 1) * 3 + down + 1) * 4
        lsr
        ldx ux+1                ; negative: -1 or 0, else 0 or 1
        beq :+
        sec
        sbc #1
:       clc
        adc #1
        sta pt
        asl
        adc pt
        sta pt
        tya
        and #1
        ldx vx+1
        beq :+
        sec
        sbc #1
:       clc
        adc #1
        adc pt
        asl
        asl
        adc #TB
        rts
l32:    .byte 0,32,64,96
qsin:   .repeat 65,I
        .incbin "../../gen/qsin.bin",I,1
        .endrepeat
rlum:   .incbin "../../gen/rtex.bin",0,256
rhue:   .incbin "../../gen/rtex.bin",256,256
