; The needle: a player that reads the song at any position, forwards or backwards. One step = the record has turned by one figure.
; Pitches are multiplied by the speed of the record, like on a real one.
        .export player_init, player_tick, player_sid, player_scale, player_seek
        .export foley, thump
        .import order0, order1, order2, patlo, pathi, notelo, notehi, abslo, abshi, wtw, wtn, insw, insad, inssr, inspw, inspd
        .import cutbase, cutlfo
        .import squares
        .importzp kick, spd
        .include "gen_const.inc"

        .zeropage
pp:     .res 2
dir:    .res 1
tpos:   .res 1                  ; 0-4 within a row
row:    .res 1
bar:    .res 1
mul1:   .res 2
mul2:   .res 2
mul3:   .res 2
mul4:   .res 2
sm:     .res 1                  ; |speed| * 128
v:      .res 1
nbar:   .res 1

        .data
note:   .res 3
wi:     .res 3                  ; place in the wave table
flo:    .res 3                  ; pitch now
fhi:    .res 3
tlo:    .res 3                  ; pitch to slide to
thi:    .res 3
pwl:    .res 3
pwh:    .res 3
pwd:    .res 3
gate:   .res 3                  ; ticks until the gate closes
wave:   .res 3
ad:     .res 3
sr:     .res 3
cut:    .res 1                  ; filter: envelope on top of the song's own curve
fenv:   .res 1
glide:  .res 1
sid:    .res 25
quiet:  .res 1
foley:  .res 1                  ; 1 mains hum on voice 1, 2 crackle on voice 3
thump:  .res 1                  ; the needle touches down: frames left
crack:  .res 1                  ; this step's scratch

        .segment "MUSIC"
player_init:
        ldx #24
        lda #0
:       sta sid,x
        sta $d400,x
        dex
        bpl :-
        lda #$1f                ; low pass, full volume
        sta sid+24
        lda #$f2                ; much resonance, voice 2
        sta sid+23
        lda #4
        sta tpos
        lda #15
        sta row
        lda #$ff
        sta bar
        rts

player_seek:                    ; the needle is put down at the start of a bar
        sec
        sbc #1
        sta bar
        lda #4
        sta tpos
        lda #15
        sta row
        rts

player_tick:
        sta dir
        lda foley
        and #2
        beq :+
        ldy row                 ; 80 steps a bar: four turns of 20
        lda row4,y
        clc
        adc tpos
        tay
        lda scr,y
        sta crack
:       lda dir
        bpl :++++
        dec tpos                ; backwards
        bpl :+++
        lda #4
        sta tpos
        dec row
        bpl :++
        lda #15
        sta row
        lda bar
        beq :+
        dec bar
:
:
:       jmp moved
:       inc tpos
        lda tpos
        cmp #5
        bne moved
        lda #0
        sta tpos
        inc row
        lda row
        cmp #16
        bne moved
        lda #0
        sta row
        inc bar
        lda bar
        cmp #BARS
        bne moved
        dec bar                 ; the last bar is silence
moved:  lda tpos
        beq events
        cmp #3
        bne steps
        lda dir                 ; two steps ahead of a new note the old one is cut off, so that the envelope starts cleanly
        bmi steps
        jsr ahead
steps:  ldx #2
:       stx v
        jsr step
        ldx v
        dex
        bpl :-
        lda fenv                ; the filter falls
        beq :+
        lsr
        lsr
        lsr
        eor #$ff
        clc
        adc fenv
        sta fenv
:       rts

events: ldy bar
        ldx order0,y
        jsr getrow
        beq ev1
        cmp #1
        bne bass
        lda #1
        sta kick
        ldx #0
        ldy #I_KICK
        lda #0
        jsr trigger
        jmp ev1
bass:   clc
        adc #22
        ldx #0
        ldy #I_BASS
        jsr trigger
ev1:    ldy bar
        ldx order1,y
        jsr getrow
        beq ev2
        pha
        ldy #0
        asl                     ; accent -> carry, slide -> minus
        php
        bcc :+
        ldy #110
:       sty cut
        plp
        bpl noslide
        pla                     ; slide: no new attack, the pitch moves
        and #$3f
        clc
        adc #23
        tay
        lda notelo,y
        sta tlo+1
        lda notehi,y
        sta thi+1
        tya
        sta note+1
        lda #1
        sta glide
        lda #4
        sta gate+1
        jmp ev2
noslide:
        lda #0
        sta glide
        lda #70
        clc
        adc cut
        sta fenv
        ldy bar
        lda leadins,y
        tay
        pla
        and #$3f
        clc
        adc #23
        ldx #1
        jsr trigger
ev2:    ldy bar
        ldx order2,y
        jsr getrow
        bne :+
        jmp steps
:       cmp #8
        bcs chord
        clc
        adc #I_DRUMS-1
        tay
        lda #0
        ldx #2
        jsr trigger
        jmp steps
chord:  ldy #I_MINOR
        asl
        bcc :+
        ldy #I_MAJOR
:       lsr
        clc
        adc #37
        ldx #2
        jsr trigger
        jmp steps
        .import leadins

; pattern x, current row -> A (and Z)
getrow: lda patlo,x
        sta pp
        lda pathi,x
        sta pp+1
        ldy row
        lda (pp),y
        rts

ahead:  ldy bar                 ; the next row, also across a bar line
        ldx row
        inx
        cpx #16
        bcc :+
        ldx #0
        iny
:       stx v
        sty nbar
        ldx order0,y
        jsr nextrow
        beq :+
        ldx #0
        jsr cutoff
:       ldy nbar
        ldx order1,y
        jsr nextrow
        beq :+
        asl
        bmi :+                  ; a slide goes on
        ldx #1
        jsr cutoff
:       ldy nbar
        ldx order2,y
        jsr nextrow
        beq nextx
        ldx #2
cutoff: lda #0
        sta gate,x
        sta ad,x
        sta sr,x
nextx:  rts
nextrow:lda patlo,x
        sta pp
        lda pathi,x
        sta pp+1
        ldy v
        lda (pp),y
        rts

; voice x, instrument y, note a
trigger:
        sta note,x
        lda insw,y
        sta wi,x
        lda insad,y
        sta ad,x
        lda inssr,y
        sta sr,x
        lda inspw,y
        beq :+
        sta pwh,x
        lda #0
        sta pwl,x
:       lda inspd,y
        sta pwd,x
        lda insgate,y
        sta gate,x
        lda note,x
        tay
        lda notelo,y
        sta flo,x
        lda notehi,y
        sta fhi,x
        rts
        .import insgate

; one step of the instrument of voice x
step:   ldy wi,x
        lda wtw,y
        cmp #$ff
        bne :+
        lda wtn,y               ; jump
        tay
        lda wtw,y
:       sta wave,x
        tya
        clc
        adc #1
        sta wi,x
        lda wtn,y
        bpl rel
        cmp #$ff
        beq keep                ; pitch stays under the slide's control
        and #$7f
        tay
        lda abslo,y
        sta flo,x
        lda abshi,y
        sta fhi,x
        jmp pulse
rel:    clc
        adc note,x
        tay
        lda notelo,y
        sta flo,x
        lda notehi,y
        sta fhi,x
        jmp pulse
keep:   lda glide
        beq pulse
        sec                     ; half the way to the goal in every step
        lda tlo,x
        sbc flo,x
        sta mul1
        lda thi,x
        sbc fhi,x
        cmp #$80
        ror
        ror mul1
        sta mul1+1
        lda flo,x
        clc
        adc mul1
        sta flo,x
        lda fhi,x
        adc mul1+1
        sta fhi,x
pulse:  lda pwl,x
        clc
        adc pwd,x
        sta pwl,x
        bcc :+
        lda pwh,x
        adc #0
        and #$0f
        sta pwh,x
:       lda gate,x
        beq :+
        dec gate,x
        rts
:       lda wave,x
        and #$fe
        sta wave,x
        rts

; once per frame: pitch * speed -> registers for the next frame
player_scale:
        lda spd+2
        ldy spd+1
        cmp #$80
        bcc :+
        lda #0
        sec
        sbc spd+1
        tay
        lda #0
        sbc spd+2
:       cmp #1
        bne :+
        cpy #0
        bne :+
        jmp plain
:       cmp #2
        bcc :+
        ldy #$ff
        lda #1
:       lsr
        tya
        ror
        sta sm                  ; |speed| * 128
        sta mul1
        sta mul3
        eor #$ff
        sta mul2
        sta mul4
        lda #>(squares)
        sta mul1+1
        lda #>(squares+1024)
        sta mul2+1
        lda #>(squares+512)
        sta mul3+1
        lda #>(squares+1536)
        sta mul4+1
        ldx #2
smul:   ldy flo,x               ; high byte of lo * speed
        lda (mul1),y
        cmp (mul2),y
        lda (mul3),y
        sbc (mul4),y
        sta v
        ldy fhi,x               ; + hi * speed
        lda (mul1),y
        sec
        sbc (mul2),y
        sta pp
        lda (mul3),y
        sbc (mul4),y
        sta pp+1
        lda pp
        clc
        adc v
        sta pp
        bcc :+
        inc pp+1
:       asl pp                  ; * 2, because the speed was * 128
        rol pp+1
        ldy offs,x
        lda pp
        sta sid,y
        lda pp+1
        sta sid+1,y
        dex
        bpl smul
        bmi rest
plain:  ldx #2
:       ldy offs,x
        lda flo,x
        sta sid,y
        lda fhi,x
        sta sid+1,y
        dex
        bpl :-
rest:   ldx #2
:       ldy offs,x
        lda pwl,x
        sta sid+2,y
        lda pwh,x
        sta sid+3,y
        lda wave,x
        sta sid+4,y
        lda ad,x
        sta sid+5,y
        lda sr,x
        sta sid+6,y
        dex
        bpl :-
        ldy bar                 ; cutoff: a value per bar, moved towards the next one row by row, plus the envelope
        lda cutbase,y
        sta pp
        lda cutlfo,y
        beq :++
        ldx row
        beq :++
:       clc
        adc pp
        sta pp
        lda cutlfo,y
        dex
        bne :-
:       lda pp
        clc
        adc fenv
        bcc :+
        lda #$ff
:       sta sid+22
        lda spd+1               ; a standing record is silent
        ora spd+2
        bne :+
        lda wave
        and #$fe
        sta sid+4
        lda wave+1
        and #$fe
        sta sid+11
        lda wave+2
        and #$fe
        sta sid+18
:       lda foley               ; the record player itself: what is heard besides the groove
        beq nofol
        lsr
        bcc :+
        lda #$a7                ; the mains hum at twice 50 Hz
        sta sid
        lda #$06
        sta sid+1
        lda #$11
        sta sid+4
        lda #$90
        sta sid+5
        lda #$40
        sta sid+6
:       ldy crack               ; a scratch passes the needle once per turn, always at the same place
        beq :+
        lda wave+2
        lsr
        bcs :+
        jsr scratch
:       lda #0
        sta crack
nofol:  lda thump
        beq :+
        dec thump
        ldy #3
        cmp #9
        bcc :++
        jsr scratch
:       rts
:       lda #$08                ; release of the thump
        sta sid+19
        rts
scratch:sty sid+15
        lda #0
        sta sid+19
        sta sid+20
        lda #$81
        sta sid+18
        rts

player_sid:
        ldx #0
:       lda sid,x
        sta $d400,x
        lda sid+7,x
        sta $d407,x
        lda sid+14,x
        sta $d40e,x
        inx
        cpx #7
        bne :-
        ldx #3
:       lda sid+21,x
        sta $d415,x
        dex
        bpl :-
        .if SOLO < 3            ; test builds: one voice alone
        lda #0
        .if SOLO <> 0
        sta $d404
        .endif
        .if SOLO <> 1
        sta $d40b
        .endif
        .if SOLO <> 2
        sta $d412
        .endif
        .endif
        rts

        .rodata
row4:   .repeat 16, I
        .byte (I .mod 4)*5
        .endrepeat
scr:    .byte $f0,0,0,$60,0,0,0,$c8,0,$30, 0,0,$ff,0,0,0,$50,$e0,0,0
offs:   .byte 0, 7, 14
