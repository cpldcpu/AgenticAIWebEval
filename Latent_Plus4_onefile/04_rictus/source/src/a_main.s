; RICTUS, a demo for the Commodore Plus/4 by Latent, 2026
; The resident part: start, the raster interrupt, the two kernels, samples.
        .include "core.inc"
        .export t1, t2, STAY, start, kpic, waitfr, shadow, smtrig, depack, get_crunched_byte
        .exportzp ek, m14, rg, kvec, pvec
        .importzp fh
        .export ktw, rn1, rn2
        .import script, musicinit, music, play, prep, patchon, patchoff, step, decrunch
        .import sk_lo, sk_hi, sr_lo, sr_hi, s_from, s_end
BASE    = 120
        .ifndef LEAD
LEAD    = 48
        .endif
        .export SUBT, CELL, SUBD, PHL, PHB
        .segment "TAB"          ; tables made at the start, one page each
SUBT:   .res 256                ; a place in the picture is stored + 28 (0-27 lie above it, 220-255 below): its line in the row
CELL:   .res 256                ; and its half row
SUBD:   .res 256                ; the line when colours come in just then
PHL:    .res 256                ; the column's angle, 64 is a quarter turn: one of 40 lines: the line in the cell
PHB:    .res 256                ; and the bitmap it lies in
D06:    .res 256                ; the scroll that fits no line, and the one that fits the next line
F06:    .res 256
HALF:   .res 256                ; line / 2
        .segment "BASIC"        ; 10 SYS4109
        .word next
        .word 10
        .byte $9e, "4109", 0
next:   .word 0
        .zeropage
fr:     .res 2                  ; frames since the start
pa:     .res 2                  ; curves for the next picture
pb:     .res 2
px:     .res 2
pan:    .res 1
sr:     .res 1                  ; the row the picture starts in, 0-6
cur:    .res 1                  ; preparation: half row shown now
lim:    .res 1                  ; no new colours before this line
tm:     .res 1
ln:     .res 1
sp:     .res 2                  ; sample: values by raster line / 2
tp:     .res 2                  ; the same for the lines above the window
mc:     .res 1                  ; the music's $FF11
smon:   .res 1                  ; bit 7: a sample is running
smleft: .res 1                  ; frames left
smnext: .res 1                  ; its next frame
tw1:    .res 2
tw2:    .res 2
tw3:    .res 2
twp:    .res 1
gb:     .res 3
st:     .res 2                  ; movement: place in the stream
sth:    .res 1
srep:   .res 1
ek:     .res 1
m14:    .res 1                  ; colour map of the first row
rg:     .res 1                  ; the column's stripes, 160-255
kvec:   .res 2                  ; kernel and preparation in use
pvec:   .res 2
        .code
        .assert * = $100d, lderror, "start"
start:  sei
        sta $ff3f
        ldx #$ff
        txs
        lda #$0b
        sta $ff06
        lda #0
        tax
:       sta $02,x
        inx
        cpx #$fc
        bne :-
        sta $ff19
        sta $ff15
        sta $ff16
        ldx #0
:       lda #0
        sta SUB,x
        lda #$1b
        sta X07,x
        inx
        bne :-
        ldx #11
:       lda dbg,x
        sta DBG,x
        dex
        bpl :-
        jsr tables
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$08
        sta $08                 ; the player adds it to its own bits
        sta $ff12
        lda #$40
        sta $ff14
        sta m14
        jsr musicinit
        lda #1
        sta $ff0b
        lda #$02
        sta $ff0a
        sta $ff09
        jmp script
dbg:    .byte "DBG!",0,0,0,0,0,0,0,0
; the sample's value for this raster line; only while one is running
smb:    bit smon
        bpl :+
        lda $ff1d
        lsr
        tay
        lda (sp),y
        sta $ff11
:       rts
.macro SMT lab                  ; the same in the lines above the window
        lda $ff1d
        lsr
        tay
        lda (tp),y
lab:    sta a:$0011
.endmacro
        .segment "PAGED"
irq:    pha                     ; line 1
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
        lda $ff1d               ; too late? then leave this picture out
        cmp #3
        bcc :+
        jmp late
:       lda m14
        sta $ff14
; every second line can take the TED one row on: 6 rows before the picture starts
        ldx sr
        lda #$7f                ; black, and no colours for now
        sta $ff06
        lda #3
        sta ln
frow:   clc
        adc #6
        and #7
        ora #$78
        sta tm                  ; the scroll that fits none of the next lines
fwt:    SMT t1
        lda ln
        cmp $ff1d
        bne fwt
        lda #0
        dex
        bmi :+
        lda #6
:       sta $ff1f
        lda tm
        sta $ff06
        inc ln
        inc ln
        lda ln
        cmp #15
        bne frow
        ldx #14
:       cpx $ff1d
        bne :-
        lda #$7f                ; colours of the first row in lines 15 and 16
        sta $ff06
        SMT t2
        ldx #Y0-3
:       cpx $ff1d
        bne :-
        lda #0
        sta $ff1f
        WASTE 32
        lda $ff1e
        sec
        sbc #BASE
        lsr
        lsr
        sta skip+1
skip:   bpl skip+2
        .res 14, $c9
        .byte $c5, $ea
        WASTE LEAD-29
        lda mc
kq:     sta $ff11               ; the music's tone again, unless a sample goes on
        ldy #0
        ldx #O
        jmp (kvec)
; ---------------------------------------------------------------- after the window
kend:   lda #$78
        sta $ff06
        inc fr
        bne :+
        inc fr+1
:       inc DBG+4
        bne :+
        inc DBG+5
:       lda skr                 ; the rest of this frame's sample
        sta sp
        lda skr+1
        sta sp+1
        lda skr
        clc
        adc #28
        sta tp
        lda skr+1
        adc #0
        sta tp+1
        lda smon                ; switch the writes in the preparation when a sample starts or ends
        cmp smold
        beq @same
        sta smold
        asl
        bcc :+
        jsr patchon
        jmp @same
:       jsr patchoff
@same:  jsr smb
        jsr music
        jsr smb
        jsr step
        jsr smb
        lda #>(@back-1)
        pha
        lda #<(@back-1)
        pha
        jmp (pvec)
@back:  jsr smb
        jsr play
        jsr smb
        jsr smset
        lda $ff1c
        lsr
        lda $ff1d
        bcs :+
        lda #0
:       cmp DBG+8               ; the latest line so far
        bcc :+
        sta DBG+8
:       pla
        tay
        pla
        tax
        pla
        rti
late:   inc DBG+6
        lda $ff1d
        sta DBG+7
        pla
        tay
        pla
        tax
        pla
        rti
; the next frame of the sample goes into the kernels
smset:  lda smleft
        beq @off
        dec smleft
        ldx smnext
        inc smnext
        lda sr_lo,x
        sta skr
        lda sr_hi,x
        sta skr+1
        lda sk_hi,x
        sta k1+2
        sta k2+2
        sta k3+2
        sta k5+2
        sta q1+2
        lda sk_lo,x
        sta k1+1
        sta k2+1
        sta q1+1
        clc
        adc #1
        sta k3+1
        sta k5+1
        bcc :+                  ; the block itself does not cross a page, but its base may
        inc k3+2
        inc k5+2
:       lda smon
        bmi @r
        lda #$80
        sta smon
        lda #$ff
        ldx #$00
        beq @p
@off:   lda smon
        bpl @r
        lda #0
        sta smon
        lda #$00
        ldx #$ff
@p:     sta k1+5
        sta k2+5
        sta k4+2
        sta q1+5
        stx kq+2
@r:     rts
smtrig: tax                     ; A: number of the sample
        lda s_from,x
        sta smnext
        lda s_end,x
        sec
        sbc s_from,x
        sta smleft
        rts
skr:    .word 0
smold:  .byte 0
; ---------------------------------------------------------------- the rubber: 65 cycles for a line; 25 when the TED takes the bus
        .align 256
kbeg:
ke:     WASTE 6                 ; two lines before new colours
        ldy HALF+1,x
k2:     lda $0100,y
        sta a:$0011
k3:     lda $0100,y             ; for the line after
        tay
        lda E14,x
        sta $ff14
kf:     sta $ff1f               ; low bits 6: one row on
        nop
        lda F06,x
        sta $ff06               ; the TED fetches the colours in the next line
        lda X07+1,x
        sta $ff07
        lda SUB+1,x
        sta $ff1f
        nop                     ; the bus is gone for most of this line ...
k4:     sty a:$0011
        lda X07+2,x
        sta $ff07
        lda SUB+2,x
        sta $ff1f
        WASTE 6                 ; ... and of this one
        lda X07+3,x
        sta $ff07
        lda SUB+3,x
        sta $ff1f
        bmi kg
        tay                     ; a line like the others, but X is three behind
        lda D06+3,x
        sta $ff06
        lda STAY,y
        ldy HALF+4,x
        inx
        inx
        inx
        inx
        nop
        nop
        nop
        sta $ff1f
        bne kl
        jmp kend
kl:     lda X07,x
        sta $ff07               ; sideways
k1:     lda $0100,y
        sta a:$0011               ; the sample; $FF11 while one is running
k0:     lda SUB,x
        sta $ff1f               ; the line of the picture
        bmi ke
        tay
        lda D06,x               ; no colours for the next line
        sta $ff06
        lda STAY,y
        ldy HALF+1,x
        inx
        .repeat 6
        nop                     ; keeps the flags of INX
        .endrepeat
        sta $ff1f               ; right of the picture: not 6 (real TED) and not 7 (VICE), or the row goes on
        bne kl
        jmp kend
kg:     inx
        inx
        inx
        ldy HALF+1,x
k5:     lda $0100,y
        tay
        WASTE 5
        lda E14,x
        sta $ff14
        jmp kf
        .assert >kbeg = >*, error, "page"
kpic:   lda X07,x
        sta $ff07
        lda #$38+((Y0+4)&7)
        sta $ff06
        jmp k0
; ---------------------------------------------------------------- the column: two lines in 130 cycles. Every line picks one of 40 lines (5 bitmaps)
        .align 256
ktw:    lda X07,x
        sta $ff07
        lda #$38+((Y0+4)&7)
        sta $ff06
        jmp kt0
kt:     lda E14,x
        ora fh
        sta $ff12
kt0:    lda SUB,x
        sta $ff1f
rn1:    lda RAIN-256,x          ; always crosses a page: 5 cycles
        sta $ff16
        lda D06,x               ; no colours for the next lines
        sta $ff06
        ldy SUB,x
        lda STAY,y
        ldy HALF,x
        WASTE 5
        sta $ff1f
q1:     lda $0100,y
        sta a:$0011
        lda E14+1,x
        ora fh
        sta $ff12
        lda SUB+1,x
        sta $ff1f
        inx
rn2:    lda RAIN-256,x
        sta $ff16
        ldy SUB,x
        lda STAY,y
        inx
        ldy X07,x
        nop
        nop
        nop
        nop
        cpx #0
        sta $ff1f
        sty $ff07               ; the column ends far left of here
        bne kt
        jmp kend
        .assert >ktw = >*, error, "page"
        .align 256
RAIN:   .incbin "../gen/rain.bin"
        .align 256
STAY:   .byte 0,1,2,3,4,5,5,5
; ---------------------------------------------------------------- helpers
        .code
tables: ldx #0
@l:     txa
        sec
        sbc #28
        bcs :+
        lda #0
:       cmp #192
        bcc :+
        lda #191
:       pha
        and #7
        sta SUBT,x
        tay
        lda STAY,y
        sta SUBD,x
        pla
        clc
        adc #8
        lsr
        lsr
        sta CELL,x
        txa                     ; 5/8 of the angle
        and #63
        sta tm
        asl
        asl
        clc
        adc tm
        bcc :+                  ; 63 * 5 = 315
        lsr
        ora #$80
        bne @m
:       lsr
@m:     lsr
        lsr
        pha
        and #7
        sta PHL,x
        pla
        lsr
        lsr
        lsr
        tay
        lda @b,y
        sta PHB,x
        txa
        clc
        adc #<(Y0+3-O)
        and #7
        ora #$38
        sta D06,x
        txa
        clc
        adc #<(Y0-O)
        and #7
        ora #$38
        sta F06,x
        txa
        sec
        sbc #O
        lsr
        sta HALF,x
        inx
        bne @l
        rts
@b:     .byte $08,$18,$20,$28,$30       ; $2000, $6000, $8000, $A000, $C000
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
        php
        ldy gb+2
        plp
        rts
shadow: rts
