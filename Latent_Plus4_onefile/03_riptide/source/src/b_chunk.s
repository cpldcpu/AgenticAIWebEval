; RIPTIDE: 64 x 40 blocks in 121 colours. A part is a map: for every block a place in a small texture and a shade. The program turns the
; map into code, nine bytes per pair of blocks; one register moves the whole texture. Water covers the picture while the next one is built.
        .include "core.inc"
        .export water, frame, mapfx, buildmap, setfx, clearmaps, showword, setshades, blackrow
        .segment "CODE2"
fx      = ex+14                 ; the effect under the water line
frame:  jsr movecut
        lda cut
        beq water
        jsr dofx
water:  inc wph
        ldx cut
        cpx #40
        bcc @some
        rts
@some:  jsr @one                ; the surface; then every other row, the time is needed elsewhere
        ldx cut
        lda cut
        cmp want
        bne @from               ; it moves: that alternates by itself
        lda wph
        and #1
        beq @from
        inx
@from:  inx
@next:  cpx #40
        bcs @r
        jsr @one
        inx
        inx
        bne @next
@r:     rts
@one:
        stx wr
        lda mapl,x
        sta wdl
        lda maph,x
        sta wdl+1
        txa
        sec
        sbc cut
        bne :+
        ldy cut
        beq :+
        lda #4                  ; the surface
        bne :++
:       lsr
        lsr
        lsr
        cmp #4
        bcc :+
        lda #3
:       ora #>WAVES
        .assert (>WAVES & 7) < 4, lderror, "waves"
        sta wsl+1
        lda r3,x
        clc
        adc wph
        and #127
        tay
        lda WAVES+$500,y        ; the rays sway
        clc
        adc wr
        and #127
        lsr
        bcc :+
        ora #$80
:       sta wsl
        txa                     ; a row of the word?
        sec
        sbc #15
        bcc @pl
        cmp wtext
        bcc @word
@pl:    jmp @plain
@word:  tay
        lda maskl,y
        sta wml
        lda maskh,y
        sta wml+1
        ldy #31
        .repeat 32
        lda (wsl),y
        ora (wml),y
        sta (wdl),y
        dey
        .endrepeat
        jmp @done
@plain: ldy #31
        .repeat 32
        lda (wsl),y
        sta (wdl),y
        dey
        .endrepeat
@done:  ldx wr
        rts
dofx:   jmp (fx)

movecut: lda cut                ; one row per frame
        cmp want
        bne :+
        rts
:
        bcs @up
        ldx cut                 ; the water sinks: row cut shows the effect again
        lda mapped
        bne @map
        jsr hueptr              ; an effect with its own colours: black at first
        lda #0
        ldy #31
:       sta (wdl),y
        dey
        bpl :-
        bmi @n
@map:   jsr entry
        ldy #0
        lda kept
        sta (wsl),y
        ldx cut
        jsr hueptr
        lda srcl,x
        sta wsl
        lda srch,x
        sta wsl+1
        ldy #31
:       lda (wsl),y
        sta (wdl),y
        dey
        bpl :-
@n:     inc cut
        bne patch
@up:    ldx cut
        cpx #40
        bcs :+
        lda mapped
        beq :+
        jsr entry
        ldy #0
        lda kept
        sta (wsl),y
:       dec cut
        ldx cut
        jsr wethue
patch:  ldx cut
        cpx #40
        bcs @r
        lda mapped
        beq @r
        jsr entry
        ldy #0
        lda (wsl),y             ; the program is cut off here; the instruction comes back later
        sta kept
        lda #$60
        sta (wsl),y
@r:     rts
kept:   .byte 0
entry:  lda ROWL,x
        sta wsl
        lda ROWH,x
        sta wsl+1
        rts
hueptr: lda mapl,x
        sta wdl
        lda maph,x
        ora #4
        sta wdl+1
        rts
wethue: jsr hueptr              ; the water's colour in row X
        lda whue,x
        ldy #31
:       sta (wdl),y
        dey
        bpl :-
        rts
mapl:   .repeat 40,I
        .byte <(MA+4+(I/2)*40)
        .endrepeat
maph:   .repeat 40,I
        .byte >(MA+4+(I/2)*40+(I & 1)*$800)
        .endrepeat
srcl:   .repeat 40,I
        .byte <(S_HUE+I*32)
        .endrepeat
srch:   .repeat 40,I
        .byte >(S_HUE+I*32)
        .endrepeat
r3:     .repeat 40,I
        .byte I*3
        .endrepeat
maskl:  .repeat 10,I
        .byte <(MASK+I*32)
        .endrepeat
maskh:  .repeat 10,I
        .byte >(MASK+I*32)
        .endrepeat
whue:   .res 5,$33
        .res 9,$dd
        .res 26,$66

places  = ex+8
; the effect for maps: ex: u, v, their speeds (8.8)
mapfx:  clc
        lda ex
        adc ex+4
        sta ex
        lda ex+1
        adc ex+5
        sta ex+1
        clc
        lda ex+2
        adc ex+6
        sta ex+2
        lda ex+3
        adc ex+7
        sta ex+3
        .repeat 4,I             ; four places of the texture, up to three quarters of a step ahead; the map says how much
        clc
        lda ex+2
.ident(.sprintf("phv%d",I)): adc #0
        lda ex+3
        adc #0
        asl
        asl
        asl
        asl
        sta wr
        clc
        lda ex
.ident(.sprintf("phu%d",I)): adc #0
        lda ex+1
        adc wr
        and #127
        sta places+I
        .endrepeat
        jmp CODEAT

; ---------------------------------------------------------------- main program
setfx:  sei
        sta fx
        stx fx+1
        cli
        rts
blackrow: jsr hueptr           ; row X
        lda #0
        ldy #31
:       sta (wdl),y
        dey
        bpl :-
        rts
clearmaps:                      ; bitmap and maps for the blocks; everything is water, still dark
        lda #<CBITS
        sta s
        lda #>CBITS
        sta s+1
        ldy #0
        lda #$0f
        ldx #$19
:       sta (s),y
        iny
        bne :-
        inc s+1
        dex
        bne :-
        ldx #>MA
        stx s+1
        ldx #$10
        tya
:       sta (s),y
        iny
        bne :-
        inc s+1
        dex
        bne :-
        ldx #39
:       jsr wethue
        dex
        bpl :-
        rts

setshades:                      ; the texture in 8 shades
        lda #>SHADES
        sta @a+2
        sta @b+2
        lda #>SHADES+1
        sta @c+2
        sta @e+2
        lda #<S_LUT
        sta @l+1
        ldx #8
@s:     stx cx
        ldy #127
@t:     ldx S_TEX,y
@l:     lda S_LUT,x
@c:     sta SHADES+$100,y
@e:     sta SHADES+$180,y
        asl
        asl
        asl
        asl
@a:     sta SHADES,y
@b:     sta SHADES+$80,y
        dey
        bpl @t
        inc @a+2
        inc @a+2
        inc @b+2
        inc @b+2
        inc @c+2
        inc @c+2
        inc @e+2
        inc @e+2
        lda @l+1
        clc
        adc #32
        sta @l+1
        ldx cx
        dex
        bne @s
        rts

pl      = $30                   ; pointers: place left, right, shade, colour
pr      = $32
ps      = $34
pc      = $36
buildmap: jsr setshades
        lda #<S_IX
        sta pl
        sta pr
        lda #>S_IX
        sta pl+1
        lda #>(S_IX+$500)
        sta pr+1
        lda #<S_SH
        sta ps
        sta pc
        lda #>S_SH
        sta ps+1
        lda #>S_HUE
        sta pc+1
        .assert <S_IX = 0 && <S_SH = 0 && <S_HUE = 0, lderror, "stage"
        lda #<CODEAT
        sta d
        lda #>CODEAT
        sta d+1
        ldx #0
@row:   stx cy
        lda d
        sta ROWL,x
        lda d+1
        sta ROWH,x
        lda mapl,x
        sta m
        lda maph,x
        sta m+1
        txa                     ; every two rows the other two of the four places
        lsr
        bcs @go
        and #1
        adc #places
        ldy #1
        sta (d),y
        adc #2
        ldy #3
        sta (d),y
        dey
        lda #$a4                ; ldy place
        sta (d),y
        ldy #0
        lda #$a6                ; ldx place
        sta (d),y
        lda d
        adc #4
        sta d
        bcc @go
        inc d+1
@go:    ldy #0
@c:     sty cx
        lda (pc),y
        beq @none
        lda (ps),y
        tax
        lda (pl),y
        pha
        lda (pr),y              ; bit 7: this block belongs to Y
        pha
        and #127
        ldy #4
        sta (d),y
        dey
        pla
        asl
        lda #$1d                ; ora abs,x
        bcc :+
        lda #$19                ; ora abs,y
:       sta (d),y
        ldy #4
        txa
        and #7
        asl
        adc #>SHADES+1
        iny
        sta (d),y
        txa
        lsr
        lsr
        lsr
        and #14
        clc
        adc #>SHADES
        ldy #2
        sta (d),y
        dey
        pla
        pha
        and #127
        sta (d),y
        dey
        pla
        asl
        lda #$bd                ; lda abs,x
        bcc :+
        lda #$b9                ; lda abs,y
:       sta (d),y
        ldy #6
        lda #$8d                ; sta abs
        sta (d),y
        iny
        lda m
        clc
        adc cx
        sta (d),y
        iny
        lda m+1
        adc #0
        sta (d),y
        lda d
        clc
        adc #9
        sta d
        bcc @none
        inc d+1
@none:  ldy cx
        iny
        cpy #32
        bne @c
        clc
        .repeat 4,I
        lda pl+I*2
        adc #32
        sta pl+I*2
        bcc :+
        inc pl+I*2+1
        clc
:       .endrepeat
        ldx cy
        inx
        cpx #40
        beq @all
        jmp @row
@all:   ldy #0
        lda #$60
        sta (d),y
        lda d
        sta ROWL+40
        lda d+1
        sta ROWH+40
        ldx #3
:       lda #0
        sta ex,x
        lda S_HEAD,x            ; the speeds
        sta ex+4,x
        dex
        bpl :-
        .repeat 4,I
        lda S_HEAD+4+I
        sta .ident(.sprintf("phu%d",I))+1
        lda S_HEAD+8+I
        sta .ident(.sprintf("phv%d",I))+1
        .endrepeat
        lda ROWL                ; nothing to show yet
        sta d
        lda ROWH
        sta d+1
        ldy #0
        lda (d),y
        sta kept
        lda #$60
        sta (d),y
        lda #1
        sta mapped
        lda #<mapfx
        ldx #>mapfx
        jmp setfx

showword:                       ; word A: 10 rows of 64 bits -> cells
        sta t
        asl
        asl
        adc t                   ; * 5
        sta s
        lda #0
        ldx #4                  ; * 16
:       asl s
        rol
        dex
        bne :-
        sta s+1
        lda s
        clc
        adc #<words
        sta s
        lda s+1
        adc #>words
        sta s+1
        lda #<MASK
        sta d
        lda #>MASK
        sta d+1
        ldy #0
@b:     sty cy
        lda (s),y
        sta cx
        ldy #0
@q:     lda #0
        asl cx
        bcc :+
        ora #$70
:       asl cx
        bcc :+
        ora #$07
:       sta (d),y
        iny
        cpy #4
        bne @q
        lda d
        clc
        adc #4
        sta d
        bcc :+
        inc d+1
:       ldy cy
        iny
        cpy #80
        bne @b
        rts
words:  .incbin "../gen/words.bin"
