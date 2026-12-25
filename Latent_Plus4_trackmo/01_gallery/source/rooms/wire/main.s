; Wire: a solid of high resolution lines, 50 pictures per second, only the edges on the near side. The picture is a block of 256 characters that
; lie column by column, two sets of them in turn. Flat lines: a whole byte of 8 dots at once, from tables; steep ones: a piece of program per x.
        .include "room.inc"
        .export enter
ROWS    = 17
ONEATATIME = 1
COL     = $0800
SCR     = $0c00
LEFT    = 12                    ; place of the block
TOP     = 0
        .include "border.inc"
        .zeropage
x1:     .res 1
y1:     .res 1
x2:     .res 1
y2:     .res 1
dx:     .res 1
dy:     .res 1
dir:    .res 1                  ; 0: down to the right, 1: up to the right
yf:     .res 1
yi:     .res 1
sf:     .res 1                  ; slope per 8 dots
si:     .res 1
sl:     .res 1                  ; slope, 0-31
em:     .res 1
p:      .res 2
ej:     .res 2                  ; the routine for the ends
bf:     .res 1                  ; 0 or 1: the set to draw into
bh:     .res 1                  ; its page
nw:     .res 1                  ; the set to be shown from the next picture on
kf:     .res 1
kp:     .res 2
ep:     .res 2
e:      .res 1
nf:     .res 2                  ; frames left
c1:     .res 1
na:     .res 1                  ; how many edges
fi:     .res 1
        .segment "PAGED"
MA:     .incbin "wire_masks.bin"
        .include "wire_code.inc"
        .include "wire_data.inc"
CHP:    .repeat 16,I
        .byte >(I*128)
        .endrepeat
LM:     .byte $ff,$7f,$3f,$1f,$0f,$07,$03,$01
RM:     .byte $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
BIT8:   .byte $80,$40,$20,$10,$08,$04,$02,$01
pos:    .res 48                 ; x, y of the corners: low bytes, then high bytes
stp:    .res 48
act:    .res 32                 ; the edges to be drawn
bcol0:  .byte 0
blin:   .byte LASTL
bcol:   .byte 0
bset:   .byte 0

picend: lda nw
        sta $ff13
        rts
effect:
        lda nf
        ora nf+1
        bne :+
        rts
:       lda nf
        bne :+
        dec nf+1
:       dec nf
        lda kf                  ; a new key every four frames
        bne @mv
        ldy #23
:       lda (kp),y
        tax
        asl
        asl
        sta stp,y
        lda SG6,x
        sta stp+24,y
        dey
        bpl :-
        lda kp
        clc
        adc #24
        sta kp
        bcc :+
        inc kp+1
:       lda #4
        sta kf
@mv:    dec kf
        ldx #23
:       lda pos,x
        clc
        adc stp,x
        sta pos,x
        lda pos+24,x
        adc stp+24,x
        sta pos+24,x
        dex
        bpl :-
        ldy #0                  ; edges that turn up or go
@ev:    lda (ep),y
        inc ep
        bne :+
        inc ep+1
:       cmp #255
        beq @wp
        tax
        stx fi
        and #$7f
        ldx na
        beq @ad
        dex
@se:    cmp act,x
        beq @rm
        dex
        bpl @se
@ad:    ldx na                  ; a new one
        sta act,x
        inc na
        bne @nx
@rm:    dec na                  ; the last one takes its place
        ldy na
        lda act,y
        sta act,x
        ldy #0
@nx:    lda fi
        bpl @ev
@wp:    lda bf
        beq :+
        jsr wipe1
        jmp @dr
:       jsr wipe0
@dr:    lda na
        sta e
        beq @z
@e:     ldx e
        ldy act-1,x
        tya
        tax
        ldy EB,x
        lda EA,x
        tax
        lda pos+24,x
        sta x1
        lda pos+25,x
        sta y1
        lda pos+24,y
        sta x2
        lda pos+25,y
        sta y2
        jsr line
        dec e
        bne @e
@z:     lda bh                  ; to be shown, and the other one is next
        sta nw
        lda bf
        eor #1
        sta bf
        lda bh
        eor #$08
        sta bh
        rts
line:   lda #0
        sta dir
        lda x2
        sec
        sbc x1
        bcs @r
        eor #$ff
        adc #1
        sta dx
        ldx x1                  ; from left to right
        ldy x2
        stx x2
        sty x1
        ldx y1
        ldy y2
        stx y2
        sty y1
        jmp :+
@r:     sta dx
:       lda y2
        sec
        sbc y1
        bcs :+
        inc dir
        eor #$ff
        adc #1
:       sta dy
        cmp dx
        beq :+
        bcs steep
:       jmp flat
steep:
; ---- steep: from top to bottom
        lda bf
        asl
        ora dir
        tax
        lda pg,x
        sta fi                  ; page of the pieces
        lda dir
        bne @up
        ldx x2
        ldy x1
        jmp @go
@up:    lda x1
        eor #$7f
        tax
        lda x2
        eor #$7f
        tay
        lda y1
        sta c1
        lda y2
        sta y1
        lda c1
        sta y2
        lda x1
        sta x2
@go:    lda SL0,x               ; a way out where the last x begins
        sta p
        lda SH0,x
        clc
        adc fi
        sta p+1
        lda SL0,y
        sta @j+1
        lda SH0,y
        adc fi
        sta @j+2
        ldy #0
        lda #$60
        sta (p),y
        lda dy
        lsr
        tax
        ldy y1
        sec
@j:     jsr $ffff
        sty yi
        ldy #0
        lda #$b9
        sta (p),y
        lda x2                  ; the rest is straight
        and #7
        tax
        lda BIT8,x
        sta em
        lda x2
        lsr
        lsr
        lsr
        tax
        lsr
        lda #0
        ror
        sta p
        lda CHP,x
        ora bh
        sta p+1
        ldy yi
        jmp @t
@l:     lda (p),y
        ora em
        sta (p),y
        iny
@t:     cpy y2
        bcc @l
        beq @l
        rts
pg:     .byte $30,$39,$42,$4b
; ---- flat: from left to right
flat:   lda dx
        bne :+
        rts
:       tax                     ; slope = dy / dx: exp(log dx - log dy)
        ldy dy
        beq @zero
        sec
        lda LGL,x
        sbc LGL,y
        sta fi
        lda LGH,x
        sbc LGH,y
        bne @hi
        ldy fi
        lda EXF,y
        sta sf
        lda EXI,y
        sta si
        lda EXS,y
        sta sl
        jmp @sl
@zero:  sty sf
        sty si
        sty sl
        tya
        beq @sl
@hi:    ldy fi
        lda EXF+256,y
        sta sf
        lda EXI+256,y
        sta si
        lda EXS+256,y
        sta sl
@sl:
        asl                     ; the place at the left end of the first byte
        asl
        asl
        sta fi
        lda x1
        and #7
        tay
        lda LM,y
        sta em
        tya
        ora fi
        tax
        lda y1
        ldy dir
        beq :+
        eor #$7f
:       sta yi
        lda #$80
        sec
        sbc OFL,x
        sta yf
        lda yi
        sbc OFH,x
        sta yi
        ldx sl                  ; how many rows a byte needs
        lda GRP,x
        sta fi
        lsr
        lsr
        lsr
        lsr
        ldy dir
        beq :+
        ora #4
:       tay
        lda ENL,y
        sta ej
        lda ENH,y
        sta ej+1
        lda x2
        lsr
        lsr
        lsr
        sta c1
        lda x1
        lsr
        lsr
        lsr
        cmp c1
        bne @long
        tax
        lda x2
        and #7
        tay
        lda em
        and RM,y
        sta em
        jmp ends
@long:  pha
        tax
        jsr ends
        lda bf                  ; the pieces between
        asl
        ora dir
        lsr
        ror
        ror
        ora fi
        sta fi
        ora c1
        tax
        lda FLL,x
        sta p
        lda FLH,x
        sta p+1
        pla
        sec
        adc fi
        tax
        lda FLL,x
        sta @j+1
        lda FLH,x
        sta @j+2
        ldy #0
        lda #$60
        sta (p),y
@j:     jsr $ffff
        ldy #0
        lda #$a5
        sta (p),y
        lda yf
        clc
        adc sf
        sta yf
        lda yi
        adc si
        sta yi
        lda x2
        and #7
        tay
        lda RM,y
        sta em
        ldx c1
ends:   txa                     ; column X
        lsr
        lda #0
        ror
        sta p
        lda CHP,x
        ora bh
        sta p+1
        lda yf
        and #$e0
        ora sl
        tax
        lda yi
        ldy dir
        beq :+
        eor #$7f
:       tay
        jmp (ej)

enter:  ldx #0
        txa
:       sta $40,x
        inx
        cpx #$5e
        bne :-
        tax
:       .repeat 16,I
        sta $2000+I*$100,x
        .endrepeat
        .repeat 4,I
        sta COL+I*$100,x
        .endrepeat
        inx
        bne :-
        ldx #23
:       lda POSL,x
        sta pos,x
        lda POSH,x
        sta pos+24,x
        dex
        bpl :-
        SETW kp, KEYS
        SETW ep, EV
        SETW nf, NFR
        lda #$28
        sta bh
        inc bf
        lda #$20
        sta nw
        lda #0                  ; the block: column by column; outside: character 0, which stays empty
        tax
:       .repeat 4,I
        sta SCR+I*$100,x
        .endrepeat
        inx
        bne :-
        ldx #15
@m:     .repeat 16,R
        txa
        asl
        asl
        asl
        asl
        ora #R
        sta SCR+(TOP+R)*40+LEFT,x
        txa
        clc
        adc #R
        tay
        lda shade,y
        sta COL+(TOP+R)*40+LEFT,x
        .endrepeat
        dex
        bmi :+
        jmp @m
:       jsr waitgo
        BORDER_ON $88, $20, >COL
:       lda mbar
        cmp #E_WIRE
        bcc :-
        jmp black
shade:  .byte $71,$71,$71,$71,$77,$77,$73,$73,$73,$73,$73,$63,$63,$63,$6d,$6d,$6d,$5d,$5d,$5d,$56,$56,$56,$4e,$4e,$4e,$44,$44,$44,$44,$44,$44
