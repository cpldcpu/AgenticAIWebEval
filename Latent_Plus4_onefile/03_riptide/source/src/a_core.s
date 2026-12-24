; RIPTIDE, a demo for the Commodore Plus/4 by Latent, 2026
; The resident part: start, interrupts for the 64 x 40 blocks, unpacking.
        .include "core.inc"
        .export dawn, start, waitfr, seteff, depack, get_crunched_byte, nothing, chunkmode, irqoff
        .import low_from, low_len, script, music, play, musicinit, decrunch, water
dbgf    = $0344                 ; debug block: "DBG!", frame, late frames
        .segment "BASIC"        ; 10 SYS4125
        .word next
        .word 10
        .byte $9e, "4125", 0
next:   .word 0
        .res $1010-$100d
        jmp music
        jmp play
        jmp water
        jmp irqoff
        .res $101d-$101c
        .assert * = $101d, lderror, "start"
start:  sei
        sta $ff3f
        ldx #$ff
        txs
        lda #$0b                ; screen off
        sta $ff06
        lda #0
        sta $ff19
        sta $ff15
        sta $ff16
        sta $ff17
        sta $ff11
        ldx #2
:       sta $00,x
        inx
        cpx #$fe
        bne :-
        ldx #3
:       lda dbg,x
        sta $0340,x
        lda #0
        sta dbgf,x
        dex
        bpl :-
        lda #<low_from
        sta s
        lda #>low_from
        sta s+1
        lda #<LOWPACK
        sta d
        lda #>LOWPACK
        sta d+1
        ldx #>(low_len+255)
        ldy #0
:       lda (s),y
        sta (d),y
        iny
        bne :-
        inc s+1
        inc d+1
        dex
        bne :-
        jsr musicinit
        jsr irqoff
        jmp script
dbg:    .byte "DBG!"
nothing: rts
        .code
; ---------------------------------------------------------------- 64 x 40 blocks
; Every text row is shown twice, four lines each, with colours from two maps: the vertical scroll register makes the TED fetch again.
; Plain raster interrupts, no need to know where the beam is. The unused lines are left out and come back as border.
ROWS    = 20
FIRST   = 5
LOW1    = 244
ADJ     = -4
SKIPPED = 202-(FIRST+ROWS*8)-ADJ
LOWN    = SKIPPED/3
UPN     = (SKIPPED-LOWN)/2
REST    = SKIPPED-LOWN-2*UPN
chunkmode:                      ; to be called with the screen off or black
        sei
        lda #0
        sta todo
        sta busy
        lda #<irqa
        sta $fffe
        lda #>irqa
        sta $ffff
        lda #$08
        sta $ff07
        sta f12
        lda $ff12
        and #3
        ora #$08
        sta $ff12
        lda #0
        sta $ff15
        lda #>MA
        sta $ff14
        lda #FIRST
        sta line
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
:       lda $ff1d               ; begin in the border
        cmp #210
        bcc :-
        lda #$3b
        sta $ff06
        lda #2
        sta $ff09
        cli
        rts
irqoff: sei                     ; screen off; only the music and the clock go on
        lda #$0b
        sta $ff06
        lda #<idle
        sta $fffe
        lda #>idle
        sta $ffff
        lda #170
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
        cli
        rts
idle:   pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
        lda $ff0b
        cmp #170
        beq :+
        jmp idle2
:       lda #14
        sta $ff0b
        jsr music
        ldx dawn                ; darkness, then a first light in the border while the last picture is unpacked
        beq :+
        dec dawn
        txa
        lsr
        lsr
        tax
        ldy glow,x
@b:     lda $ff1e               ; a write to a colour register leaves a bright dot: do it where the screen does not show it
        cmp #160
        bcc @b
        cmp #178
        bcs @b
        sty $ff19
:       inc fr
        bne :+
        inc fr+1
:       inc dbgf
        bne :+
        inc dbgf+1
:       jmp irqexit
dawn:   .byte 0
glow:   .byte 0,$06,$16,$14,$2b,$24,$14,$16,$06,0,0,0,0,0,0,0
idle2:  lda #170
        sta $ff0b
        jsr play
        jmp irqexit
        .segment "IRQS"
line:   .byte 0
up:     .byte 0
todo:   .byte 0
irqa:   pha                     ; line 5 of a text row
        lda #>MB
        sta $ff14
        lda #$3f
        sta $ff06
        lda #2
        sta $ff09
        lda line
        clc
        adc #4
        sta line
        sta $ff0b
        lda #<irqb
        sta $fffe
        .assert >irqa = >irqb, lderror, "page"
        pla
        rti
irqb:   pha
        lda #>MA
        sta $ff14
        lda #$3b
        sta $ff06
        lda #2
        sta $ff09
        lda line
        cmp #FIRST+ROWS*8-4
        bcs @end
        adc #4
        sta line
        sta $ff0b
        lda #<irqa
        sta $fffe
        pla
        rti
@end:   lda #202
        sta $ff1d
        lda #LOW1
        sta $ff0b
        lda #2
        sta $ff0a
        sta up
        lda #<other
        sta $fffe
        lda #>other
        sta $ffff
        txa
        pha
        tya
        pha
        cli
        inc fr
        bne :+
        inc fr+1
:       inc dbgf
        bne :+
        inc dbgf+1
:       jsr music
        inc todo                ; pictures to draw: a slow one borrows time from the next
        lda busy
        beq @go
        lda todo
        cmp #3
        bcc irqexit
        inc dbgf+2              ; more than a frame behind
        dec todo
        jmp irqexit
@go:    inc busy
@more:  jsr effect
        dec todo
        bne @more
        dec busy
        lda todo                ; one came in between
        bne @go
        lda $ff1d               ; for the curious: the line where it was done
        sta dbgf+3
irqexit:
        pla
        tay
        pla
        tax
        pla
        rti
effect: jmp (evec)
other:  pha
        lda #2
        sta $ff09
        lda $ff0b
        cmp #LOW1
        bne @hi
        lda #LOW1-LOWN-REST
        sta $ff1d
        lda #<300
        sta $ff0b
        lda #3
        sta $ff0a
        pla
        rti
@hi:    lda #<(300-UPN)
        sta $ff1d
        dec up
        bne :+
        lda #FIRST
        sta line
        sta $ff0b
        lda #2
        sta $ff0a
        lda #<irqa
        sta $fffe
        lda #>irqa
        sta $ffff
        pla
        rti
:       txa                     ; half a frame later: the player's second call
        pha
        tya
        pha
        jsr play
        jmp irqexit
        .code
; ---------------------------------------------------------------- helpers
waitfr: sta wl+1                ; A/X: frame number
        stx wh+1
wfl:    lda fr+1
wh:     cmp #0
        bcc wfl
        bne wfr
        lda fr
wl:     cmp #0
        bcc wfl
wfr:    rts
seteff: sei
        sta evec
        stx evec+1
        cli
        rts
depack: sta gb                  ; A/X: end of the packed data
        stx gb+1
        jmp decrunch
get_crunched_byte:
        lda gb
        bne :+
        dec gb+1
:       dec gb
        sty gb+2
        ldy #0
        lda (gb),y
        php                     ; the caller wants the flags of the byte
        ldy gb+2
        plp
        rts
