; The computer's side of the loader, for the C64. Call ld_init once, with the KERNAL switched on and interrupts allowed. ld_get brings the next byte
; of the stream in A and keeps X and Y; the I/O area must be visible. Interrupts may come at any time and may change the VIC's bank if they
; read $DD00, change bits 0 and 1 and write it back; ld_bank holds these bits for the loader. 1541 as drive 8 to 11.
; Drive program, protocol and format of the disk come from the Plus/4 trackmo section. Zero page: ld_src (2), ld_cnt, ld_t, ld_bank; buffer: ld_buf, one page.
ld_init:lda #<drvcode
        sta ld_src
        lda #>drvcode
        sta ld_src+1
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
        sei
        lda $dd00                       ; let go of all lines, keep the bank
        and #3
        sta ld_bank
        sta $dd00
:       bit $dd00                       ; until the drive's program runs and says busy
        bvs :-
        rts
ld_open:lda $ba                         ; the drive we came from
        jsr $ffb1
        lda #$6f
        jmp $ff93
ld_mw:  .byte 32
ld_hi:  .byte $04
ld_lo:  .byte $60
        .byte "W-M"
ld_me:  .byte $04,$60,"E-M"
; ---- one byte. LDSPLIT: this part goes into the segment RES
        .ifdef LDSPLIT
        .segment "RES"
        .endif
ld_get: stx ld_px
        ldx ld_p
        beq ld_fill
ld_g2:  lda ld_buf,x
        inc ld_p
        ldx ld_px
        rts
ld_fill:tya                             ; take a whole sector at once, so the drive can look for the next one while this one is used
        pha
        ldy #0
:       bit $dd00                       ; busy: CLK is low
        bvc :-
        ldx #20                         ; the drive still prepares its first byte
:       dex
        bne :-
ld_byte:lda ld_bank                     ; the computer gives the clock with ATN: every edge brings two bits. First edge: down
        ora #8
        sta $dd00
        jsr ld_wait
        lda $dd00                       ; bits 0 and 1 in CLK and DATA
        ldx ld_bank
        stx $dd00                       ; up
        and #$c0
        lsr
        lsr
        sta ld_t
        jsr ld_wait-1
        lda ld_bank
        ora #8
        tax
        lda $dd00                       ; bits 2 and 3
        stx $dd00
        and #$c0
        ora ld_t
        lsr
        lsr
        sta ld_t
        jsr ld_wait-1
        lda $dd00                       ; bits 4 and 5
        ldx ld_bank
        stx $dd00
        and #$c0
        ora ld_t
        lsr
        lsr
        sta ld_t
        jsr ld_wait-1
        lda $dd00                       ; bits 6 and 7
        and #$c0
        ora ld_t
        eor #0
        sta ld_buf,y
        iny
        bne ld_byte
        lda ld_bank                     ; the sector is over: one more edge down and up, and the drive says busy
        ora #8
        sta $dd00
        jsr ld_wait
        jsr ld_wait
        lda ld_bank
        sta $dd00
        jsr ld_wait
        jsr ld_wait
        pla
        tay
        ldx #0
        jmp ld_g2
        nop
ld_wait:nop                             ; the drive answers within 15 microseconds
        nop
        nop
        nop
        rts
ld_p:   .byte 0
ld_px:  .byte 0
