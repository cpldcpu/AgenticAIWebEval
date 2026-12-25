; Column: every line picks one of 800 ready-made lines (50 angles of a quarter turn x 16 rows of texture, four bitmaps)
; with the row pointer $FF1A/$FF1B, $FF1F and $FF12, its place on the screen (row pointer: cells, $FF07: dots) and a colour.
        .include "room.inc"
        .export enter
N       = 152
Y0      = 20
KX      = $0400                 ; ring of 256 lines, stored twice: place in cells ...
KF      = $0600                 ; ... and dots
LUM     = $0800                 ; brightness for each angle, as it is now
        .ifndef BASE
BASE    = 96
        .endif
        .ifndef LEAD
LEAD    = 7
        .endif
        .zeropage
t:      .res 2                  ; the room's frames
ln:     .res 1
tm:     .res 1
vph:    .res 1                  ; the texture's place, 0-127
p1:     .res 1
p2:     .res 1
rot:    .res 1
pt:     .res 2
ba:     .res 2                  ; which copy of BA: with voice 1's high bits
fade:   .res 1                  ; 0-7: brightness taken away, in steps
fd:     .res 1
fp:     .res 1
quit:   .res 1
        .segment "MEM"
        .incbin "twist_maps.bin"
        .assert * = $A000, lderror, "maps"
CMAP:   .res 40, $00            ; ivory and dark: filled in by the fade
        .res 88
        .res $80
T1:     .incbin "twist_T1.bin"
        .res $A400-$A300
        .res 256
RL:     .incbin "twist_RL.bin"
RH:     .incbin "twist_RH.bin"
LUM0:   .incbin "twist_LUM.bin"
BA:     .incbin "twist_BA.bin"
SV:     .incbin "twist_SV.bin"
VB:     .incbin "twist_VB.bin"
HUE:    .incbin "twist_HUE.bin"
        .assert T1 = $A100 && RL = $A500 && BA = $A800, lderror, "tables"
; ---------------------------------------------------------------- the picture
kl:     .repeat N, I            ; 65 cycles for each line, X: the texture's place
        .ident(.sprintf("L%d",I)): lda #0
        sta $ff1b
        .ident(.sprintf("H%d",I)): lda #0
        sta $ff1a
        WASTE 7
        lda #$38+((Y0+3+I)&7)   ; no colours in the next line
        sta $ff06
        lda HUE+(I&127),x
        .ident(.sprintf("U%d",I)): ora #0
        tay
        sta $ff1f               ; right of the picture: not 6 or 7, or the TED moves the row pointer on (so no hue 6, 7, 14, 15)
        lda VB+(I&127),x
        .ident(.sprintf("B%d",I)): adc #0
        sta $ff12
        sty $ff16
        .ident(.sprintf("F%d",I)): lda #0
        sta $ff07
        lda SV+(I&127),x
        sta $ff1f
        .endrepeat
        jmp kend
prep:   ldx p1
        .repeat N, I            ; writes the values into the code above
        clc
        lda T1+I,x
        ldy p2
        adc T1+I,y
        clc
        adc rot
        tay
        sec
        lda RL,y
        sbc KX+I,x
        sta .ident(.sprintf("L%d",I))+1
        lda RH,y
        sbc #0
        sta .ident(.sprintf("H%d",I))+1
        lda KF+I,x
        sta .ident(.sprintf("F%d",I))+1
        lda (ba),y
        sta .ident(.sprintf("B%d",I))+1
        lda LUM,y
        sta .ident(.sprintf("U%d",I))+1
        .endrepeat
        rts
        .segment "PAGED"
irq:    SAVE
        lda $ff1d
        cmp #6
        bcc :+
        jmp late
:       lda #$A0
        sta $ff14
        lda #$08
        ora fh
        sta $ff12
        lda #$7c
        sta $ff06
        lda #7
        sta ln
frow:   clc                     ; no colours before line 15
        adc #6
        and #7
        ora #$78
        sta tm
        lda ln
:       cmp $ff1d
        bne :-
        lda #0
        sta $ff1f
        lda tm
        sta $ff06
        inc ln
        lda ln
        cmp #14
        bne frow
        ldx #14
:       cpx $ff1d
        bne :-
        lda #$7f                ; the only colours: one row for the whole picture
        sta $ff06
        lda #0
        sta $ff1f
        ldx #Y0-3
:       cpx $ff1d
        bne :-
        lda #0
        sta $ff1f
        lda #<1000              ; the line above the window: empty cells
        sta $ff1b
        lda #>1000
        sta $ff1a
        WASTE 2
        SYNC BASE, LEAD
        lda #$38+((Y0+4)&7)
        sta $ff06
        ldx vph
        clc                     ; stays clear all the way down
        jmp kl
kend:   WASTE 34
        lda #$7f
        sta $ff06
        jsr play
        inc t
        bne :+
        inc t+1
:       jsr frame
        lda t
        and #1
        bne :+
        jsr dim
:       STAMP
out:    LEAVE
late:   inc DBG+6
        lda $ff1d
        sta DBG+7
        jmp out
; ---------------------------------------------------------------- the next picture
frame:  lda t                   ; two new lines of the snake come in at the bottom: SX + 2 * (t & 1023)
        asl
        sta p1
        sta rot
        sta pt
        lda t+1
        and #3
        rol
        clc
        adc #>SX
        sta pt+1
        lda t
        and #127
        sta vph
        lda p1
        clc
        adc t
        eor #$80
        sta p2
        lda #>BA
        ora fh
        sta ba+1
        lda p1
        clc
        adc #<(N-2)
        tax
        ldy #0
        jsr one
        inx
        iny
        jsr one
        jmp prep
one:    lda (pt),y
        lsr
        lsr
        lsr
        sta KX,x
        sta KX+256,x
        lda (pt),y
        and #7
        ora #$18
        sta KF,x
        sta KF+256,x
        rts
; one of 8 steps to the light or away from it: an eighth of LUM in each call, then the two fixed colours
dim:    lda fd
        beq @done
        lda fade
        asl
        asl
        asl
        asl
        sta tm
        ldx fp
@l:     lda LUM0,x
        sec
        sbc tm
        bcs :+
        lda #0
:       sta LUM,x
        inx
        txa
        and #31
        bne @l
        stx fp
        txa
        bne @done
        lda #7                  ; ivory 7, dark 4: $78 and $48
        sec
        sbc fade
        sta @b+1                ; ivory's brightness: low half of the first map
        sec
        sbc #3
        bcs :+
        lda #0
:       asl
        asl
        asl
        asl
@b:     ora #0
        pha
        lda #$88
        ldx fade
        cpx #7
        bne :+
        lda #0
:       ldx #39
:       sta CMAP+$400,x
        dex
        bpl :-
        pla
        ldx #39
:       sta CMAP,x
        dex
        bpl :-
        lda fade
        clc
        adc fd
        cmp #8
        bcs @end
        sta fade
        rts
@end:   lda #0
        sta fd
@done:  rts
; ---------------------------------------------------------------- called by the script
enter:  ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        tax
:       lda SX
        lsr
        lsr
        lsr
        sta KX,x
        sta KX+256,x
        lda SX
        and #7
        ora #$18
        sta KF,x
        sta KF+256,x
        lda #0
        sta LUM,x
        inx
        bne :-
        lda #$08
        sta b12
        lda #7
        sta fade
        lda #$ff
        sta fd
        jsr waitgo
        sei
        jsr frame
        lda #0
        sta $ff19
        sta $ff15
        SETW $fffe, irq
        lda #5
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        cli
        lda #E_TWIST-1          ; the light goes out in the last bar
:       cmp mbar
        bne :-
        lda #7
:       cmp mrow
        bne :-
        lda #1
        sta fd
        lda #E_TWIST
:       cmp mbar
        bne :-
        jmp black
        .segment "LOW"
SX:     .incbin "twist_SX.bin"
