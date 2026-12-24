; SLIVER: the opening picture. 160 x 200 pixels, and every second line has its own colours: the TED is made to fetch the next of
; four colour maps by moving the vertical scroll register along with the beam. In a cell of 4 x 2 pixels two colours are free,
; two more are free for every pair of lines. The picture opens and closes as a slit: closed lines show an empty map.
        .include "core.inc"
        .export tiger, tigerend
        .import music, play
        .importzp f12
PICT    = $2000                 ; bitmap, 8 KB; colour maps at $4000, $4800, $5000, $5800; an empty one at $6000
W14     = $6800                 ; working tables, 4 x 25 line pairs: map, colour 00, colour 11
W15     = $6880
W16     = $6900
S15     = $6a00                 ; the colours of the open picture
S16     = $6a80
BASE    = 58                    ; $FF1E at the earliest arrival of the interrupt; found by tracing
LEAD    = 12
OPENED  = 58                    ; frames until it is open
        .zeropage
wid:    .res 1                  ; the slit: pairs on each side of the middle, 0-50
tf:     .res 1
        .code
tiger:  lda #0                  ; begin; ends with tigerend
        sta $ff19
        sta wid
        sta tf
        lda #<tirq
        sta $fffe
        lda #>tirq
        sta $ffff
        lda #$18
        sta $ff07
        lda #$08
        sta $ff12
        sta f12
        lda #$60
        sta $ff14
        ldx #99
:       sta W14,x
        dex
        bpl :-
        lda #0
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
        lda #$38
        sta $ff06
        cli
        ldx #50                 ; the slit opens slowly at first
@open:  lda wid
        cmp #50
        beq @is
        ldx #4
        cmp #2
        bcc :+
        ldx #1
:       jsr wait
        ldx wid
        lda #49
        sec
        sbc wid
        jsr openpair
        lda #50
        clc
        adc wid
        jsr openpair
        inc wid
        bne @open
@is:    rts
wait:   lda fr                  ; X frames
:       cmp fr
        beq :-
        dex
        bne wait
        rts
tigerend:                       ; the slit closes
@c:     dec wid
        ldx #1
        jsr wait
        lda #49
        sec
        sbc wid
        jsr shut
        lda #50
        clc
        adc wid
        jsr shut
        lda wid
        bne @c
        sta f12
        rts
index:  pha                     ; pair A -> place in the tables X, map in A
        and #3
        tay
        pla
        lsr
        lsr
        clc
        adc p25,y
        tax
        rts
p25:    .byte 0,25,50,75
maps:   .byte $40,$48,$50,$58
openpair: jsr index
        lda S15,x
        sta W15,x
        lda S16,x
        sta W16,x
        lda maps,y
        sta W14,x
        rts
shut:   jsr index
        lda #0
        sta W15,x
        sta W16,x
        lda #$60
        sta W14,x
        rts

.macro WASTE n
        .if (n) .mod 2
        bit $00
        .repeat ((n)-3)/2
        nop
        .endrepeat
        .else
        .repeat (n)/2
        nop
        .endrepeat
        .endif
.endmacro
tirq:   pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
        lda $ff0b               ; the second half of the music's frame?
        beq :+
        jmp second
:       nop
        nop
        bit $00
        WASTE 29
        lda $ff1e               ; where is the beam? wait for the rest
        sec
        sbc #BASE
        lsr
        lsr
        sta skip+1
skip:   bpl skip+2
        .res 14, $c9
        .byte $c5, $ea
        .assert >(skip+2) = >(skip+18), lderror, "the slide crosses a page"
        WASTE LEAD
        ldx #0
row:    .repeat 4,P             ; two lines each, 25 free cycles per line
        lda W14+P*25,x
        sta $ff14
        lda #$38+((2+2*P) & 7)  ; the line of the next fetch
        sta $ff06
        WASTE 6
        lda W15+P*25,x
        sta $ff15
        lda W16+P*25,x
        sta $ff16
        .if P < 3
        WASTE 9
        .endif
        .endrepeat
        inx
        cpx #25
        beq done
        jmp row
done:   lda #0
        sta $ff15
        sta $ff16
        lda #$38
        sta $ff06
        lda #<290
        sta $ff0b
        lda #3
        sta $ff0a
        jsr music
        inc fr
        bne :+
        inc fr+1
:       inc $0344
        bne out
        inc $0345
out:    pla
        tay
        pla
        tax
        pla
        rti
second: lda #0
        sta $ff0b
        lda #2
        sta $ff0a
        jsr play
        jmp out
