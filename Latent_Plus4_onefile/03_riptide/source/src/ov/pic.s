; RIPTIDE: a picture over water. 160 x 200 pixels, new colours on every second line (the TED is made to fetch the next of four colour maps by
; moving the vertical scroll register along with the beam), and every pair of lines shifted sideways by 0-7 dots, new in every frame.
        .include "../core.inc"
BASE    = 22                    ; $FF1E just before the earliest arrival; the interrupt comes in two groups, 20 apart
LEAD    = 8                     ; cycles behind the slide: 6 to 11 are right in both plus4emu and VICE
CLOSED  = $60                   ; the empty map
p1      = ex                    ; movement of the two waves
p2      = ex+1
goal    = ex+2                  ; height of the storm wanted, 0-6: pairs above the water line swim too
q       = $30
lv      = $31
cnt     = $32
a1      = $33
a2      = $35
        .code
        jmp init
        jmp open
        jmp storm
        jmp flood
        jmp leave
.macro WASTE n
        .if (n) = 0
        .elseif (n) .mod 2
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
init:                           ; the screen is off; WA and WB are unpacked
        ldx #99
@p:     stx q
        ldy #$14                ; at rest: 4 dots
        tya
        sta W07,x
        jsr shut
        dex
        bpl @p
        lda #0                  ; heights: flat above the water line, growing below
        sta p1
        sta p2
        sta $ff15
        sta $ff16
        ldx #99
@l:     stx q
        txa
        sec
        sbc #70
        bcs :+
        lda #0
        beq :++
:       lsr
        lsr
        clc
        adc #1
        cmp #7
        bcc :+
        lda #6
:       sta lv
        jsr height
        ldx q
        dex
        bpl @l
        sei
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$08
        sta f12
        lda $ff12
        and #3
        ora #$08
        sta $ff12
        lda #CLOSED
        sta $ff14
        lda #0
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
:       lda $ff1d
        cmp #230
        bcc :-
        lda #$38
        sta $ff06
        cli
        rts
wait:   lda fr                  ; X frames
:       cmp fr
        beq :-
        dex
        bne wait
        rts
; pair q -> place in the tables X, map Y
index:  lda q
        and #3
        tay
        lda q
        lsr
        lsr
        clc
        adc p25,y
        tax
        rts
p25:    .byte 0,25,50,75
maps:   .byte $40,$48,$50,$58
openp:  jsr index
        lda S15,x
        sta W15,x
        lda S16,x
        sta W16,x
        lda maps,y
        sta W14,x
        rts
shut:   txa
        pha
        jsr index
        lda colour
        sta W15,x
        sta W16,x
        lda #CLOSED
        sta W14,x
        pla
        tax
        rts
colour: .byte 0
; the picture opens from the water line, up and down
open:   lda #0
        sta cnt
@o:     lda #69
        sec
        sbc cnt
        bcc :+
        sta q
        jsr openp
:       lda #70
        clc
        adc cnt
        cmp #100
        bcs :+
        sta q
        jsr openp
:       ldx #1
        lda cnt
        cmp #6
        bcs :+
        ldx #4
:       jsr wait
        inc cnt
        lda cnt
        cmp #70
        bne @o
        rts
; the storm climbs out of the water: pair after pair starts to swim. A: strength 1-6
storm:  sta goal
        lda #69
        sta cnt
@s:     ldx cnt
@p:     stx q
        ldx #2
        jsr wait
        lda goal
        sta lv
        jsr height
        lda cnt                 ; and the water rises with it
        sec
        sbc #1
        sta cnt
        tax
        bpl @p
        rts
; the water swallows the picture, from below, in colour A
flood:  sta colour
        jsr fill
        lda #99
        sta q
@f:     jsr shut
        lda q
        and #1
        bne :+
        ldx #1
        jsr wait
:       dec q
        bpl @f
        rts
; darker and darker, then the screen is off
leave:  lda colour
        sec
        sbc #$10
        bcs :+
        lda #0
:       sta colour
        ldx #99
@a:     stx q
        jsr shut
        dex
        bpl @a
        jsr fill
        ldx #5
        jsr wait
        lda colour
        bne leave
        ldx #2
        jsr wait
        jmp J_OFF
fill:   lda colour              ; the empty map gets this colour: brightness, then hue
        lsr
        lsr
        lsr
        lsr
        sta t
        asl
        asl
        asl
        asl
        ora t
        ldx #0
:       .repeat 4,I
        sta CLOSED*$100+I*$100,x
        .endrepeat
        inx
        bne :-
        lda colour
        and #15
        sta t
        asl
        asl
        asl
        asl
        ora t
:       .repeat 4,I
        sta CLOSED*$100+$400+I*$100,x
        .endrepeat
        inx
        bne :-
        lda #0                  ; the first cell stays black: the TED reads its brightness too early
        .repeat 25,I
        sta CLOSED*$100+$400+I*40
        .endrepeat
        rts
; pair q gets waves of height lv: the high bytes of its two addresses in the wave code (9 bytes per pair)
height: lda #0
        sta a1+1
        lda q
        asl
        asl
        rol a1+1
        asl
        rol a1+1
        adc q                   ; * 9; carry is clear
        bcc :+
        inc a1+1
        clc
:       adc #<(wcode+2)
        sta a1
        lda a1+1
        adc #>(wcode+2)
        sta a1+1
        lda lv
        asl
        pha
        ora #0
        clc
        adc #>WA
        ldy #0
        sta (a1),y
        pla
        clc
        adc #>WB
        ldy #3
        sta (a1),y
        rts
irq:    pha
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
        WASTE 17
        lda $ff1e
        sec
        sbc #BASE
        lsr
        lsr
        cmp #17                 ; far too late (the first one after the screen was off): leave this picture out
        bcs done
        sta skip+1
skip:   bpl skip+2
        .res 14, $c9
        .byte $c5, $ea
        .assert >(skip+2) = >(skip+18), lderror, "the slide crosses a page"
        WASTE LEAD
        jmp lines
done:   lda #0
        sta $ff15
        sta $ff16
        lda #$38
        sta $ff06
        lda #<290
        sta $ff0b
        lda #3
        sta $ff0a
        cli
        jsr J_MUSIC
        inc fr
        bne :+
        inc fr+1
:       inc $0344
        bne :+
        inc $0345
:       dec p1
        dec p1
        dec p1
        inc p2
        inc p2
        ldy p1
        ldx p2
        clc
wcode:  .include "../../gen/waves.inc"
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
        jsr J_PLAY
        jmp out
        .segment "FLI"
lines:  ldy #0
        .repeat 100,Q           ; 45 cycles for two lines
        lda W14+(Q .mod 4)*25+Q/4
        sta $ff14
        lda #$38+((2+2*Q) & 7)
        sta $ff06
        WASTE 6
        lda W15+(Q .mod 4)*25+Q/4
        sta $ff15
        lda W16+(Q .mod 4)*25+Q/4
        sta $ff16
        lda W07+(Q .mod 4)*25+Q/4
        sta $ff07,y
        .endrepeat
        jmp done
