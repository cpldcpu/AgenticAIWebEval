; The longer border (from SLIVER): the raster lines after ROWS rows of picture are left out and come back as border, half of them below, half
; above; there the CPU is nearly twice as fast. A frame keeps its 312 lines. Needs: ROWS; `effect` (once per frame, may be interrupted and may
; borrow time from the next frame), `picend` (end of the picture; may use A, X), bset/bcol/blin/bcol0/bi (see the rooms)
SKIP    = 200-ROWS*8
LASTL   = <(3+ROWS*8)
PASS    = SKIP/32               ; 32 lines each time round: ROWS = 21, 17, 13
        .zeropage
busy:   .res 1
todo:   .res 1
bi:     .res 1
lps:    .res 1                  ; times round to go
        .code
irq:    pha
        lda $ff09
        sta $ff09
        txa
        pha
        ldx bi                  ; the colour bands and the character sets of the picture
        bmi @other
        lda bset,x
        pha
        lda bcol,x
        nop
        nop
        nop
        nop
        nop
        nop
        sta $ff15
        sta $ff19
        nop                     ; the characters change in the next line
        nop
        nop
        nop
        pla
        sta $ff13
        inc bi
        ldx bi
        lda blin,x
        sta $ff0b
        cmp #LASTL
        bne :+
        lda #$80
        sta bi
:       pla
        tax
        pla
        rti
@other: lda $ff0b
        cmp #LASTL
        beq @pic
        cmp #224
        beq @low
        cmp #253
        beq @sync
        lda #<(290-256-16+2)    ; line 290: upper border
        sta $ff1d
        dec lps
        bne @up
        ldx #0
        lda blin
        cmp #LASTL              ; no bands at all?
        bne :+
        ldx #$80
:       stx bi
        sta $ff0b
        lda #2
        sta $ff0a
        pla
        tax
        pla
        rti
@up:    pla
        tax
        pla
        rti
@sync:  lda #PASS
        sta lps
        lda bcol0               ; out of sight: the colour above the picture; music
        sta $ff15
        sta $ff19
        lda #<290
        sta $ff0b
        lda #3
        sta $ff0a
        tya
        pha
        cld
        jsr play
        pla
        tay
        pla
        tax
        pla
        rti
@low:   ldx lps                 ; lower border
        lda @lo-1,x
        sta $ff1d
        dec lps
        bne @up
        lda #253
        sta $ff0b
        pla
        tax
        pla
        rti
@lo:    .byte 224-15,224-18,224-18 ; so that a frame has 312 lines
@pic:   lda #202                ; end of the picture
        sta $ff1d
        lda #224
        sta $ff0b
        lda #PASS
        sta lps
        jsr picend
        tya
        pha
        cli
        .ifdef ONEATATIME       ; two sets of characters in turn: a late picture is a late picture
        lda busy
        beq :+
        inc DBG+6
        jmp @ex
:       inc busy
        jsr effect
        STAMP
        dec busy
        .else
        inc todo                ; pictures to draw: a slow one borrows time from the next
        lda busy
        beq @go
        lda todo
        cmp #3
        bcc @ex
        inc DBG+6               ; more than a frame behind
        sta DBG+7
        cmp #5
        bcc @ex
        dec todo                ; give one up
        jmp @ex
@go:    inc busy
@more:  jsr effect
        STAMP
        dec todo
        bne @more
        dec busy
        lda todo                ; one came in between
        bne @go
        .endif
@ex:    pla
        tay
        pla
        tax
        pla
        rti
; switches the picture on: A: $FF07, X: the character set
.macro BORDER_ON ff07, chset, colpage
        sei
        SETW $fffe, irq
        lda #chset
        sta $ff13
        lda #ff07
        sta $ff07
        lda #0
        sta b12
        lda fh
        sta $ff12
        lda #colpage
        sta $ff14
        lda #0
        sta $ff15
        sta $ff19
        lda #$80
        sta bi
        lda #LASTL
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
:       lda $ff1d               ; switch on in the border
        cmp #230
        bcc :-
        lda #$1b
        sta $ff06
        cli
.endmacro
