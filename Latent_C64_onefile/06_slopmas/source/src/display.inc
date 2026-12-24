; ---- the display: snow in six bands of eight sprites (raster interrupt), the change from picture to text and the frame (timers of CIA 2)
        .code
display:lda #TOPL
        sta bandy
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #<(19656-1)         ; two timers, each once per frame: at the end of the picture and below the text
        sta $dd04
        sta $dd06
        lda #>(19656-1)
        sta $dd05
        sta $dd07
        lda #$11
        ldx #210
:       cpx $d012
        bne :-
        ldy #SPLIT
:       dey
        bne :-
        sta $dd0e
        ldx #251
:       cpx $d012
        bne :-
        sta $dd0f
        lda #$83
        sta $dd0d
        lda #TOPL+1
        sta $d012
        lda #1
        sta $d019
        sta $d01a
        lda #$ff
        sta $d015
        cli
        rts
SPLIT   = 4

nmi:    pha
        lda $dd0d
        lsr
        bcc below
        lda #0                  ; the row between is black in both modes, so none of these writes needs an exact place
        sta $d021
        lda #$1b
        sta $d011
        lda #$08
        sta $d016
        lda #$02
        sta $d018
        lda #$ff                ; snow falls behind the letters, in the dark
        sta $d01b
        lda #11
        .repeat 8, i
        sta $d027+i
        .endrepeat
        pla
        rti
below:  txa
        pha
        tya
        pha
        lda #$3b
        sta $d011
        lda #$18
        sta $d016
        lda #$08
        sta $d018
        lda sky
        sta $d021
        lda #0
        sta $d01b
        lda #1
        .repeat 8, i
        sta $d027+i
        .endrepeat
        inc frame
        bne :+
        inc frame+1
:       lda busy
        beq :+
        inc late
:       inc fall                ; one line further down
        lda fall
        cmp #42
        bcc :+
        lda #0
        sta fall
        inc fallp
:       clc
        adc #TOPL
        sta bandy
        ldx #0
:       sta $d001,x
        inx
        inx
        cpx #16
        bne :-
        clc
        adc #1
        sta $d012
        lda #0
        sta band
        inc swayc
        lda swayc
        lsr
        and #63
        tax
        lda SWAY,x              ; and a little to the side
        ldx #0
        clc
:       sta $d000,x
        adc #48
        inx
        inx
        cpx #16
        bne :-
        ldy #0                  ; the ninth bits: x = 48 * i + sway
        lda $d00a               ; sprite 5: 240 + sway
        cmp #240
        bcs :+
        ldy #$20
:       tya
        ora #$c0
        sta $d010
        jsr music
        pla
        tay
        pla
        tax
        pla
        rti

irq:    pha
        txa
        pha
        tya
        pha
        lda band                ; pictures of this band: the pattern falls with the bands
        sec
        sbc fallp
        sta pt
        asl
        asl
        adc pt
        ldx #7
:       and #7
        ora #SNOWP
        sta SCREEN+$3f8,x
        adc #3
        dex
        bpl :-
        lda bandy               ; the next band begins where this one ends
        clc
        adc #42
        bcs iend
        sta bandy
        ldx #14
:       sta $d001,x
        dex
        dex
        bpl :-
        inc band
        clc
        adc #1
        cmp #249
        bcs iend
        sta $d012
iend:   lda #1
        sta $d019
        pla
        tay
        pla
        tax
        pla
        rti
