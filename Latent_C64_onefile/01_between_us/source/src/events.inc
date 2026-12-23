; ---------------------------------------------------------------- the script: [frames to wait][command][parameters]...
; Runs in the interrupt, once per frame, so every event falls on its frame. Commands start with the parameter in A, Y = 0.
events: lda whpos               ; the wheel turns all the time
        clc
        adc whspd
        sta whpos
        lda whpos+1
        adc whspd+1
        sta whpos+1
        and #3
        cmp whlast
        beq ev0
        sta whlast
        asl
        asl
        asl
        asl
        asl
        clc
        adc #RIMCODE
        ldx #0
:       sta $c000+40+4,x
        adc #1
        inx
        cpx #32
        bne :-
ev0:    lda tpace
        beq :+
        dec tpace
:       lda pcnt
        beq :+
        dec pcnt
:       lda flash
        beq ev1
        tax
        dec flash
        lda flashtab,x
        sta $d020
        sta bgcol+1
        sta floor+1
ev1:    lda swait
        beq evgo
        dec swait
        rts
evgo:   ldy #0
        lda (zscr),y            ; command
        tax
        inc zscr
        bne :+
        inc zscr+1
:       lda cmdhi,x
        pha
        lda cmdlo,x
        pha
        lda (zscr),y
        rts                     ; jump to the command
evnext: tya                     ; Y = number of parameters
        clc
        adc zscr
        sta zscr
        bcc :+
        inc zscr+1
:       ldy #0
        lda (zscr),y
        inc zscr
        bne :+
        inc zscr+1
:       sta swait
        cmp #0
        beq evgo
        dec swait
        rts

cmdlo:  .byte <(c_end-1), <(c_nop-1), <(c_prep-1), <(c_go-1), <(c_wave-1), <(c_wob-1), <(c_paint-1), <(c_dark-1)
        .byte <(c_text-1), <(c_tclr-1), <(c_tcol-1), <(c_wheel-1), <(c_bg-1), <(c_wcol-1), <(c_flash-1), <(c_sky-1), <(c_flow-1)
cmdhi:  .byte >(c_end-1), >(c_nop-1), >(c_prep-1), >(c_go-1), >(c_wave-1), >(c_wob-1), >(c_paint-1), >(c_dark-1)
        .byte >(c_text-1), >(c_tclr-1), >(c_tcol-1), >(c_wheel-1), >(c_bg-1), >(c_wcol-1), >(c_flash-1), >(c_sky-1), >(c_flow-1)

c_end:  lda zscr                ; stay here
        bne :+
        dec zscr+1
:       dec zscr
        lda #1
        sta swait
        rts
c_nop:  jmp evnext
c_prep: clc
        adc #1
        ldx req                 ; the last one is not done yet: count it as a fault
        beq :+
        inc late
:       sta req
        iny
        jmp evnext
c_go:   sta mspd
        ldx req
        beq :+
        inc late
:       iny
        lda (zscr),y
        sta mspd+1
        iny
        jmp evnext
c_wave: sta wgoal               ; amplitude, shape, speed lo, hi
        iny
        lda (zscr),y
        clc
        adc #>wavesrc
        sta wbase+1
        iny
        lda (zscr),y
        sta pspd
        iny
        lda (zscr),y
        sta pspd+1
        iny
        lda #2
        sta tdirty
        jmp evnext
c_wob:  sta ogoal               ; in step with the wave: together they look like a screw that turns
        lda phase+1
        sta ophase+1
        iny
        lda (zscr),y
        sta ospd
        iny
        lda (zscr),y
        sta ospd+1
        iny
        lda #2
        sta tdirty
        jmp evnext
c_paint:sta ppace               ; frames per group, first group, groups, glaze
        iny
        lda (zscr),y            ; first group
        pha
        asl
        sta pidx
        lda #0
        sta pdst+1
        pla
        asl
        asl
        asl
        rol pdst+1
        asl
        rol pdst+1
        asl
        rol pdst+1
        asl
        rol pdst+1
        clc
        adc #<(kern + 11)
        sta pdst
        lda pdst+1
        adc #>(kern + 11)
        sta pdst+1
        iny
        lda (zscr),y
        sta pleft
        iny
        lda (zscr),y
        tax
        lda glazelo,x
        sta pgl
        lda glazehi,x
        sta pgl+1
        lda #0
        sta pcnt
        iny
        jmp evnext
c_dark: ora #$80                ; the dark shade of the vase: colour RAM of character row 0
        sta darkreq
        iny
        jmp evnext
c_text: sta tp                  ; text lo, hi, x, second x offset, frames per letter
        iny
        lda (zscr),y
        sta tp+1
        iny
        lda (zscr),y
        sta tpx
        iny
        lda (zscr),y
        sta tdual
        iny
        lda (zscr),y
        sta tcnt
        lda #0
        sta tpace
        iny
        jmp evnext
c_tclr: lda #0
        sta tcnt
        lda #<TEXTCH
        sta tclr
        lda #>TEXTCH
        sta tclr+1
        jmp evnext
c_tcol: ora #$80                ; the main program does it
        sta tcolreq
        iny
        jmp evnext
c_wheel:sta whspd
        iny
        lda (zscr),y
        sta whspd+1
        iny
        jmp evnext
c_bg:   sta $d020
        sta bgcol+1
        sta floor+1
        sta flashtab+1
        iny
        jmp evnext
c_wcol: sta wcol1+1             ; wheel: middle, light, dark
        iny
        lda (zscr),y
        sta wcol2+1
        iny
        lda (zscr),y
        bmi :+                  ; bit 7: hide the rim (its dark shade cannot take colours above 7)
        ora #$80
        sta rimreq
        lda #$ff                ; draw it again
        sta whlast
        iny
        jmp evnext
:       lda #$ff
        ldx #31
:       sta $c000+40+4,x
        dex
        bpl :-
        iny
        jmp evnext
c_flash:sta flash
        iny
        jmp evnext

c_sky:  tax                     ; 0 = off, else the sky's number; speed lo, hi
        beq :+
        sta skyreq
        bne :++
:       lda #$80
        sta skypend
        lda flashtab+1
        sta bgcol+1
:       iny
        lda (zscr),y
        sta skyspd
        iny
        lda (zscr),y
        sta skyspd+1
        ora skyspd
        bne :+
        sta skypos+1            ; a sky that stands still starts at its top
:       iny
        jmp evnext
c_flow: sta flreq               ; 0 = stop, else glaze + 1; speed lo, hi
        cmp #0
        bne :+
        sta flon
:       iny
        lda (zscr),y
        sta flspd
        iny
        lda (zscr),y
        sta flspd+1
        iny
        jmp evnext

flash:  .byte 0
flashtab:.byte 0, 0, 10, 10, 7, 7, 1, 1
