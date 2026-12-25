; The computer's side of the loader. Call ld_init once, with the ROM switched on. ld_get brings the next byte of the stream in A and
; keeps X and Y. Interrupts may come at any time, only $01 belongs to the loader. For the 1541 and the 1551, as drive 8 or 9. Zero page: ld_src (2), ld_cnt, ld_x; buffer: $0200-$02FF.
ld_init:
        ldx #0                          ; a 1551? Then its port chip is there: drive 8 at $FEF0, drive 9 at $FEC0
        lda $ae
        lsr
        bcc :+
        ldx #$30
:       txa
        eor #$f0
        sta ld_p0+1
        sta ld_p1+1
        clc
        adc #2
        sta ld_q0+1
        sta ld_q1+1
        sta ld_q2+1
        sta ld_q3+1
        sta ld_q4+1
        adc #1
        sta ld_t0+1
        sta ld_t1+1
        sta ld_t2+1
        sta ld_t3+1
        sta ld_t4+1
        sta ld_t5+1
        sta ld_t6+1
        sta ld_t7+1
        sei
ld_t5:  lda $fef3                       ; the KERNAL still needs it as it was
        pha
        lda #$55
ld_t0:  sta $fef3
        lda #$aa
ld_t1:  sta $fef3
        nop
ld_t2:  lda $fef3
        eor #$aa
        sta ld_cnt
        lda #0
ld_t3:  sta $fef3
        sta ld_src                      ; something else on the bus
ld_t4:  lda $fef3
        ora ld_cnt
        tax
        pla
ld_t6:  sta $fef3
        txa
        cli
        sta ld_type                     ; 0: a 1551
        tax
        bne :+
        lda #<drv51
        sta ld_src
        lda #>drv51
        sta ld_src+1
        jmp @go
:       lda #<drvcode
        sta ld_src
        lda #>drvcode
        sta ld_src+1
@go:
        lda #(drvmax+31)/32
        sta ld_cnt
@block: jsr ld_open
        ldx #5
:       lda ld_mw,x                     ; "M-W", address, 32 bytes; stored backwards
        jsr $ffa8
        dex
        bpl :-
        ldy #0
:       lda (ld_src),y
        jsr $ffa8
        iny
        cpy #32
        bne :-
        jsr $ffae
        lda ld_src
        clc
        adc #32
        sta ld_src
        bcc :+
        inc ld_src+1
:       lda ld_lo
        clc
        adc #32
        sta ld_lo
        bcc :+
        inc ld_hi
:       dec ld_cnt
        bne @block
        jsr ld_open
        ldx #4
:       lda ld_me,x
        jsr $ffa8
        dex
        bpl :-
        jsr $ffae
        sei                             ; from here on $01 belongs to the loader
        lda ld_type
        bne ld_i41
        lda #<ld_get51                  ; the 1551's way: the entry becomes a jump there
        sta ld_raw+1
        lda #>ld_get51
        sta ld_raw+2
        lda #$4c
        sta ld_raw
        ldx #0                          ; 40 milliseconds: our program runs in the drive, but does not send yet
        ldy #$f0
:       pha
        pla
        pha
        pla
        inx
        bne :-
        iny
        bne :-
        lda #0
        sta ld_cnt
ld_t7:  sta $fef3                       ; data lines: in
ld_q0:  sta $fef2
        rts
ld_i41:
        lda #$08
        sta $01
:       bit $01                         ; until the drive's program runs and says busy
        bvs :-
        lda $01                         ; what the port's other bits read as: they get into the byte and are taken out again
        and #$3b
        sta ld_k+1
        lsr
        lsr
        eor ld_k+1
        sta ld_src
        lda ld_k+1
        lsr
        lsr
        lsr
        lsr
        eor ld_src
        eor #1                          ; bit 2, ATN: is set in the third reading
        sta ld_k+1
        rts
ld_open:lda $ae                         ; the drive we came from
        jsr $ffb1
        lda #$6f
        jmp $ff93
ld_mw:  .byte 32
ld_hi:  .byte $04
ld_lo:  .byte $60
        .byte "W-M"
ld_me:  .byte $04,$60,"E-M"
; ---- one byte (LDSEG: the segment for this part, if the starter and the resident part live apart)
        .ifdef LDSPLIT
        .segment "RES"
        .endif
; The page $0200 takes one sector as soon as the program needs it: so the drive can look for the next one while this one is unpacked.
ld_get: stx ld_px
        ldx ld_p
        beq ld_fill
ld_g2:  lda $0200,x
        inc ld_p
        ldx ld_px
        rts
ld_fill:tya
        pha
        ldy #0
:       jsr ld_raw
        sta $0200,y
        jsr ld_d2                       ; the drive needs a moment between two bytes
        iny
        bne :-
        pla
        tay
        ldx #0
        beq ld_g2
ld_p:   .byte 0
ld_px:  .byte 0
ld_raw: stx a:ld_x                      ; three bytes: ld_init may put a jump here
        lda ld_cnt
        beq ld_new
ld_go:  ldx #$0c                        ; ATN down
        stx $01
        jsr ld_d1
        ldx #$08
        lda $01
        stx $01                         ; up
        lsr
        lsr
        jsr ld_d2
        ldx #$0c
        eor $01
        stx $01
        lsr
        lsr
        jsr ld_d2
        ldx #$08
        eor $01
        stx $01
        lsr
        lsr
        jsr ld_d2
        eor $01
ld_k:   eor #0
        ldx ld_x
        dec ld_cnt
        beq ld_end
        rts
ld_new: bit $01                         ; busy: CLK is low
        bvc ld_new
        jsr ld_d1                       ; the drive still prepares its first byte: 60 microseconds
        jsr ld_d1
        jsr ld_d1
        jsr ld_d1
        jmp ld_go
ld_end: pha                             ; end of the sector: one more edge down and up, and the drive says busy
        lda #$0c
        sta $01
        jsr ld_d1                       ; CLK may still be low from the last bits, so there is nothing to wait for but time
        jsr ld_d1
        lda #$08
        sta $01
        jsr ld_d1
        pla
        rts
ld_d1:  nop
        nop
ld_d2:  nop                             ; the drive answers within 15 microseconds: 27 cycles
        nop
        nop
        nop
        nop
        nop
        rts
; ---- the 1551: turn DAV (bit 6) round, wait until ACK (bit 7) follows, take the byte
ld_get51:
        lsr ld_cnt                      ; 0 and 1 in turn
        bcs ld_odd
        lda #1
        sta ld_cnt
        lda #$40
ld_q1:  sta $fef2
ld_q2:  bit $fef2
        bpl ld_q2
ld_p0:  lda $fef0
        rts
ld_odd: lda #0
ld_q3:  sta $fef2
ld_q4:  bit $fef2
        bmi ld_q4
ld_p1:  lda $fef0
        rts
ld_type:.byte 0
