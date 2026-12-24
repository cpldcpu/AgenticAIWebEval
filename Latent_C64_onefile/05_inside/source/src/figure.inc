; ---- somebody in front of you, always two, four and six squares away: the corridor repeats, so it is you.
; The distance never changes, so three sizes are enough. Cells $FE are not drawn
        .segment "MORE"
drawfig:lda #0
        jsr figdir
        lda #2                  ; the same behind you
figdir: sta t
        lda #0                  ; angle between the figure and the middle of the view
        sec
        sbc pa
        tay
        lda t
        sbc pa+1
        and #3
        beq :+
        cmp #3
        bne fno
        tya                     ; left of the middle
        cmp #256-FIGA
        bcc fno
        bcs :++
:       tya
        cmp #FIGA
        bcs fno
:       clc
        adc #FIGA
        tay
        lda FIGCOL,y
        cmp #2
        bcc fno2
        cmp #32
        bcs fno2
        sta fc
        lda px                  ; four phases of walking in one square
        rol
        rol
        rol
        and #3
        ldx buf
        beq :+
        ora #4
:       tay
        lda FIGEL,y
        sta fgo+1
        lda FIGEH,y
        sta fgo+2
        ldx fc
fgo:    jsr $ffff
        lda fc                  ; ceiling and floor behind it have to be drawn again next time
        ldx buf
        beq :+
        clc
        adc #34
:       tax
        ldy #5
        lda #FIGK0
:       cmp old0-2,x
        bcc :+
        sta old0-2,x
:       inx
        dey
        bne :--
fno:
fno2:   rts

; at the beginning of the scene the figure becomes code: lda #two shades, sta place,x - for each buffer and phase.
; It lies where the third texture would be, because this room has only two
buildfig:
        lda #0
        sta to
        sta v                   ; buffer * 4 + phase
        lda #>(TEX+$4000)
        sta to+1
bphase: ldy v
        lda to
        sta FIGEL,y
        lda to+1
        sta FIGEH,y
        lda #2
        sta fs
bsize:  lda v
        and #3
        asl
        asl
        ora fs
        tax
        lda FIGL,x
        sta fl+1
        lda FIGH,x
        sta fl+2
        ldx fs
        lda FIGN,x
        sta fh
        lda FIGR,x
        sta fr
        ldx #0
frow:   stx u
        ldy fr
        ldx fs
        lda ROWL,y
        sec
        sbc FIGW2,x
        sta dst
        lda ROWH,y
        sbc #0
        ldy v
        cpy #4
        bcc :+
        clc
        adc #8
:       sta dst+1
        lda FIGW,x
        sta fw
        ldx u
fl:     lda $ffff,x
        inx
        cmp #$fe
        beq fskip
        ldy #1
        sta (to),y
        dey
        lda #$a9
        sta (to),y
        ldy #2
        lda #$9d
        sta (to),y
        iny
        lda dst
        sta (to),y
        iny
        lda dst+1
        sta (to),y
        lda to
        clc
        adc #5
        sta to
        bcc fskip
        inc to+1
fskip:  inc dst
        bne :+
        inc dst+1
:       dec fw
        bne fl
        inc fr
        dec fh
        bne frow
        dec fs
        bmi :+
        jmp bsize
:       ldy #0
        lda #$60
        sta (to),y
        inc to
        bne :+
        inc to+1
:       inc v
        lda v
        cmp #8
        beq :+
        jmp bphase
:       rts
