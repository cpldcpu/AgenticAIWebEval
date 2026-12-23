; LOCKED GROOVE - Latent C64 one-file 04
; One number runs the show: the angle of the record (sector 0-19 and 16 bits of fraction). Each frame adds the speed.
; Figures, painted light and music are all read from it. At speed 1.0 the record turns by one figure per picture.
        .include "gen_const.inc"
        .export start, jobs
        .import player_init, player_tick, player_sid, player_scale
        .import paint, P, R, sinu, cosu, orient, ptrU, ptrL, ordA, ordB, posetab, posecol, rpmH, rpmL
        .import script, texts, digitmap, ramps, waves
        .export squares
        .exportzp kick, spd
        .import foley, thump

SCRA    = $4000
SCRB    = $C000
SET1    = $04                   ; screen +0, characters +$1000
SET2    = $06                   ; characters +$1800
BANKA   = $02                   ; $DD00: $4000
BANKB   = $00                   ; $C000
BOTTOM  = 251

frame   = $0344                 ; debug block: "DBG!", frame, overruns, last raster line of the work
overrun = $0346
endline = $0348
dbgpos  = $034A

        .zeropage
pr1:    .res 2                  ; pointers into the tables of squares: lo(a+b), lo(a-b), hi, hi
pr2:    .res 2
pr3:    .res 2
pr4:    .res 2
py1:    .res 2
py2:    .res 2
py3:    .res 2
py4:    .res 2
offx:   .res 1                  ; centre - radius
offy:   .res 1
afrac:  .res 2                  ; angle: fraction lo, hi, sector
sector: .res 1
spd:    .res 3                  ; speed: fraction lo, hi, whole sectors (signed)
acc:    .res 3                  ; added to the speed each frame
ticks:  .res 1                  ; steps the music has to make in this frame (signed)
idx12:  .res 1                  ; 0-11: the angle within a sector
rot60:  .res 1                  ; paint index
nrot60: .res 1
work:   .res 1
shownl: .res 1                  ; 0 or 128: the list on the screen
fend:   .res 1
t4:     .res 1
tcol:   .res 1
tq:     .res 2
newrad: .res 1
view:   .res 1                  ; 0 the record, 1 the ring alone, 2 the figures stand and are seen from the side
muxi:   .res 1
busy:   .res 1
kick:   .res 1
t0:     .res 1
t1:     .res 1
wait_:  .res 2
sp:     .res 2                  ; script pointer
rp:     .res 2                  ; row pointer of the text
rad:    .res 1
rady:   .res 1
radgoal:
radt:   .res 1                  ; radius wanted
radyt:  .res 1
lift:   .res 14                 ; light that runs outwards from the label, per ring
liftt:  .res 1
kickamt:.res 1
mreq:   .res 1                  ; jobs for the main program
mtext:  .res 1
mpaint: .res 3
mside:  .res 1
mx:     .res 1
my:     .res 1
mp:     .res 2
mq:     .res 2
shown:  .res 3
rampn:  .res 1
dimmer: .res 1
tdelay: .res 1
mpanel: .res 1
pcol:   .res 3

        .segment "BASIC"        ; 10 SYS2061
        .word next
        .word 10
        .byte $9e, "2061", 0
next:   .word 0

        .code
start:  sei
        lda #$35
        sta $01
        ldx #$ff
        txs
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d011
        sta $d020
        sta $d021
        sta $d015
        sta $d017
        sta $d01b
        sta $d01c
        sta $d01d
        sta $d010
        ldx #2
:       sta 0,x
        inx
        bne :-
:       sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        sta $0340,x
        inx
        bne :-
        ldx #3
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        lda #$c8
        sta $d016
        lda #SET1
        sta $d018
        lda $dd02
        ora #3
        sta $dd02
        lda #BANKA
        sta $dd00
        lda #RADIUS
        sta rad
        sta rady
        sta radt
        sta radyt
        jsr positions
        ldx #19
:       lda ordA,x
        sta oA,x
        sta oA+128,x
        lda ordB,x
        sta oB,x
        sta oB+128,x
        dex
        bpl :-
        lda #$ff
        sta shown
        sta shown+1
        sta shown+2
        lda #7
        sta dimmer
        lda #<script
        sta sp
        lda #>script
        sta sp+1
        lda #1
        sta wait_
        jsr player_init
        jsr figures
        lda #<irqB
        sta $fffe
        lda #>irqB
        sta $ffff
        lda #<nmi0
        sta $fffa
        lda #>nmi0
        sta $fffb
        lda #$1b
        sta $d011
        lda #BOTTOM
        sta $d012
        lda #1
        sta $d01a
        asl $d019
        lda #$81                ; timer A of CIA 2 as NMI
        sta $dd0d
        cli
        jmp main

; radius -> table pointers. position = centre - r + (2r * (128 + 127 sin)) / 256
setradius:
        lda #CX+24-10
        sec
        sbc rad
        sta offx
        lda rad
        asl
        sta pr1
        sta pr3
        lda #>sqlo
        sta pr1+1
        lda #>sqhi
        sta pr3+1
        lda pr1
        eor #$ff
        sta pr2
        sta pr4
        lda #>snlo
        sta pr2+1
        lda #>snhi
        sta pr4+1
        lda #CY+50-10
        sec
        sbc rady
        sta offy
        lda rady
        asl
        sta py1
        sta py3
        ldx #>sqlo
        stx py1+1
        ldx #>sqhi
        stx py3+1
        eor #$ff
        sta py2
        sta py4
        ldx #>snlo
        stx py2+1
        ldx #>snhi
        stx py4+1
        rts

; where each of the 240 angles lies on the screen
positions:
        lda #0
        sta newrad
        jsr setradius
        ldx #0
:       ldy sinu,x
        lda (pr1),y
        cmp (pr2),y
        lda (pr3),y
        sbc (pr4),y
        clc
        adc offx
        sta posx,x
        lda (py1),y             ; -cos(a) = sin(a - 90 degrees)
        cmp (py2),y
        lda (py3),y
        sbc (py4),y
        clc
        adc offy
        ldy plus60,x
        sta posy,y
        inx
        cpx #240
        bne :-
        rts

; ---- the picture for the next frame: 20 figures from top to bottom --------------------------------------
; Place p (0-19) lies at angle idx12 + 12p; the figure painted there is number p - sector.
figures:
        ldx sector              ; paint index: 60 - (3 * sector + idx12 / 4)
        lda afrac+1             ; idx12 = fraction * 12
        lsr
        clc
        adc afrac+1
        ror
        lsr
        lsr
        lsr
        lsr
        sta idx12
        lsr
        lsr
        clc
        adc sector
        adc sector
        adc sector
        eor #$ff
        sec
        adc #60
        cmp #60
        bcc :+
        sbc #60
:       sta nrot60
        lda shownl
        eor #$80
        sta fend
        ora #19
        tax
        lda view
        beq floop
        jmp ring
floop:  lda idx12
        cmp #6
        lda oA,x
        bcc :+
        lda oB,x
:       tay
        sec
        sbc sector
        bcs :+
        adc #20
:       sta work                ; which figure
        lda times12,y
        clc
        adc idx12
        cmp #240
        bcc :+
        sbc #240
:       tay
        sty t0
        lda orient,y
        sta t1
        lda posx,y
        ldy t1
        cpy #10
        bcc :+
        sbc xturn               ; turned figures of side B
:       sta nx,x
        ldy t0
        lda posy,y
        sta ny,x
        ldy work
        lda posetab,y
        tay
        lda posecol,y
        sta nc,x
        tya
        ldy t1
        clc
        adc ptrU,y
        sta npu,x
        ldy work
        lda posetab,y
        ldy t1
        clc
        adc ptrL,y
        sta npl,x
        cpx fend
        beq fdone
        dex
        jmp floop
fdone:  rts

; the ring without the record: any two radii
ring:   stx t4
        jsr setradius
        ldx t4
rloop:  lda idx12
        cmp #6
        lda oA,x
        bcc :+
        lda oB,x
:       tay
        sec
        sbc sector
        bcs :+
        adc #20
:       sta work
        lda times12,y
        clc
        adc idx12
        cmp #240
        bcc :+
        sbc #240
:       sta t0
        tay
        lda orient,y
        sta t1
        lda sinu,y
        tay
        lda (pr1),y
        cmp (pr2),y
        lda (pr3),y
        sbc (pr4),y
        clc
        adc offx
        sta nx,x
        ldy t0
        lda cosu,y
        tay
        lda (py1),y
        cmp (py2),y
        lda (py3),y
        sbc (py4),y
        clc
        adc offy
        sta ny,x
        ldy work
        lda posetab,y
        ldy view
        cpy #2
        beq stand
        tay
        sta t0
        lda posecol,y
        sta nc,x
        ldy t1
        lda t0
        clc
        adc ptrU,y
        sta npu,x
        lda t0
        clc
        adc ptrL,y
        sta npl,x
        jmp rnext
stand:  tay
        clc
        adc #128+5*11           ; upper bank: angle 0
        sta npu,x
        tya
        clc
        adc #16                 ; lower bank: a set of its own
        sta npl,x
        txa
        and #$7f
        tay
        lda depth,y             ; far away: dark
        sta nc,x
rnext:  cpx fend
        beq :+
        dex
        jmp rloop
:       rts

; ---- interrupts --------------------------------------------------------------------------------------------
; Line 251: sound, the first eight sprites, colours, then the work for the next frame.
irqB:   pha
        txa
        pha
        tya
        pha
        lda #<(FIRST_NMI)       ; the three switches of character set and bank, 48 lines apart, come as NMIs
        sta $dd04
        lda #>(FIRST_NMI)
        sta $dd05
        lda #%00010001
        sta $dd0e
        lda #<(48*63-1)
        sta $dd04
        lda #>(48*63-1)
        sta $dd05
        lda #BANKA
        sta $dd00
        lda #SET1
        sta $d018
        jsr player_sid
        lda busy
        beq :+
        inc overrun
        asl $d019
        jmp leave
:       inc busy
        lda shownl              ; the finished list becomes the visible one
        eor #$80
        sta shownl
        tax
        .repeat 8, I
        lda nx+I,x
        sta $d000+2*I
        lda ny+I,x
        sta $d001+2*I
        lda npu+I,x
        sta SCRA+$03f8+I
        lda npl+I,x
        sta SCRB+$03f8+I
        lda nc+I,x
        sta $d027+I
        .endrepeat
        txa
        ora #8
        sta muxi
        lda ny,x
        sta t4
        lda #<irqM
        sta $fffe
        lda #>irqM
        sta $ffff
        lda t4
        clc
        adc #22
        sta $d012
        asl $d019
        cli                     ; from here on the sprite interrupts may come in between
        jsr light
        lda nrot60
        sta rot60
        ldx rot60
        lda view
        bne :+
        jsr paint
:       jsr run_script
        jsr turn
        jsr music
        jsr figures
        inc frame
        bne :+
        inc frame+1
:       lda $d012
        sta endline
        lda $d011
        asl
        lda #0
        rol
        sta endline+1
        lda endline             ; the latest end so far, counted from line 256 - 5 on
        cmp dbgpos
        bcc :+
        ldx endline+1
        bne :+
        sta dbgpos
:       dec busy
leave:  pla
        tay
        pla
        tax
        pla
        rti

irqM:   pha
        txa
        pha
        tya
        pha
muxmore:
        ldx muxi                ; sprite x mod 8 is free again
        txa
        and #7
        tay
        lda npu,x
        sta SCRA+$03f8,y
        lda npl,x
        sta SCRB+$03f8,y
        lda nc,x
        sta $d027,y
        tya
        asl
        tay
        lda nx,x
        sta $d000,y
        lda ny,x
        sta $d001,y
        inx
        stx muxi
        txa
        and #$7f
        cmp #20
        beq :+
        lda ny-8,x
        clc
        adc #22
        sta $d012
        sbc #1
        cmp $d012               ; already there: go on
        bcc muxmore
        asl $d019
        jmp leave
:       lda #<irqB
        sta $fffe
        lda #>irqB
        sta $ffff
        lda #BOTTOM
        sta $d012
        asl $d019
        jmp leave

nmi0:   pha
        lda #SET2
        sta $d018
        lda #<nmi1
        sta $fffa
        lda #>nmi1
        sta $fffb
        lda $dd0d
        pla
        rti
nmi1:   pha
        lda #BANKB
        sta $dd00
        lda #SET1
        sta $d018
        lda #<nmi2
        sta $fffa
        lda #>nmi2
        sta $fffb
        lda $dd0d
        pla
        rti
nmi2:   pha
        lda #SET2
        sta $d018
        lda #0
        sta $dd0e
        lda #<nmi0
        sta $fffa
        lda #>nmi0
        sta $fffb
        lda $dd0d
        pla
        rti

; ---- the record turns -----------------------------------------------------------------------------------------
turn:   lda spd                 ; speed += acceleration
        clc
        adc acc
        sta spd
        lda spd+1
        adc acc+1
        sta spd+1
        lda spd+2
        adc acc+2
        sta spd+2
        lda afrac
        clc
        adc spd
        sta afrac
        lda afrac+1
        adc spd+1
        sta afrac+1
        lda spd+2
        adc #0
        sta ticks               ; whole sectors passed: that many steps of music
        clc
        adc sector
        bpl :+
        clc
        adc #20
:       cmp #20
        bcc :+
        sbc #20
:       sta sector
        ldx #0
        jsr breathe
        ldx #1
breathe:
        lda rad,x               ; the ring breathes: rad and rady move towards their goals
        cmp radgoal,x
        beq :++
        bcc :+
        dec rad,x
        inc newrad
        rts
:       inc rad,x
        inc newrad
:       rts

music:  lda ticks
        beq done
        bmi back
:       lda #1
        jsr player_tick
        dec ticks
        bne :-
        beq done
back:   lda #$ff
        jsr player_tick
        inc ticks
        bne back
done:   jmp player_scale

; ---- light: the bass drum starts a wave at the label that runs outwards through the grooves -----------
light:  inc liftt
        lda liftt
        and #1
        bne :++
        ldx #12
:       lda lift,x
        sta lift+1,x
        dex
        bpl :-
        lda lift
        beq :+
        dec lift
:       lda kick
        beq :+
        lda kickamt
        sta lift
        lda #0
        sta kick
:       lda liftt               ; R(zone, value) = ramp(value + lift(zone)), half of the rings per frame
        lsr
        bcs :+
        jmp odd
:
        .repeat 13, Z
        .if Z = 6
        rts
odd:
        .endif
        lda lift+Z
        clc
        adc rampbase+Z
        tay
        .repeat 8, V
        lda rampbuf+V,y
        sta R+Z*8+V
        .endrepeat
        .endrepeat
        rts

; ---- script ------------------------------------------------------------------------------------------------------
; entries: frames to wait (word), then commands up to 0
run_script:
        lda wait_
        bne :+
        dec wait_+1
:       dec wait_
        lda wait_
        ora wait_+1
        beq :+
        rts
:       jsr next_byte
        beq endcmds
        asl
        tax
        lda cmds-2,x
        sta mjmp+1
        lda cmds-1,x
        sta mjmp+2
mjmp:   jsr $ffff
        jmp :-
endcmds:
        jsr next_byte
        sta wait_
        jsr next_byte
        sta wait_+1
        rts
next_byte:
        ldy #0
        lda (sp),y
        inc sp
        bne :+
        inc sp+1
:       cmp #0
        rts

cmds:   .word c_speed, c_accel, c_text, c_paint, c_ramp, c_kick, c_side, c_radius, c_song, c_dim, c_figs, c_frac, c_panel, c_view, c_foley
c_speed:
        jsr next_byte
        sta spd
        jsr next_byte
        sta spd+1
        jsr next_byte
        sta spd+2
        rts
c_accel:
        jsr next_byte
        sta acc
        jsr next_byte
        sta acc+1
        jsr next_byte
        sta acc+2
        rts
c_text: jsr next_byte
        sta mtext
        rts
c_paint:
        jsr next_byte
        sta mpaint
        jsr next_byte
        sta mpaint+1
        jsr next_byte
        sta mpaint+2
        lda #1
        sta mreq
        rts
c_ramp: jsr next_byte           ; colours of the light: 16 entries
        asl
        asl
        asl
        asl
        tay
        ldx #0
:       lda ramps,y
        sta rampbuf,x
        iny
        inx
        cpx #16
        bne :-
        dey                     ; above the ramp: its last colour
        lda ramps,y
:       sta rampbuf,x
        inx
        cpx #32
        bne :-
        rts
c_foley:jsr next_byte           ; hum and crackle; 8 = the needle touches down
        cmp #8
        bne :+
        lda #12
        sta thump
        rts
:       sta foley
        rts
c_kick: jsr next_byte
        sta kickamt
        rts
c_side: jsr next_byte
        sta mside
        rts
c_radius:
        jsr next_byte
        sta radt
        jsr next_byte
        sta radyt
        rts
c_view: jsr next_byte
        sta view
        inc newrad
        rts
        .import player_seek
c_song: jsr next_byte
        jmp player_seek
c_dim:  ldx #0                  ; first ramp entry per ring
:       jsr next_byte
        sta rampbase,x
        inx
        cpx #13
        bne :-
        rts
c_figs: jsr next_byte
        sta $d015
        rts
c_panel:                        ; colours of number, text, logo
        ldx #0
:       jsr next_byte
        sta pcol,x
        inx
        cpx #3
        bne :-
        stx mpanel
        rts
c_frac: lda #0
        sta afrac
        sta afrac+1
        rts

; ---- main program: text, numbers, painting the record -------------------------------------------------------------
main:   jsr jobs
        lda mside
        beq main
        jsr doside
        jmp main

jobs:   lda mreq
        beq :+
        jsr dopaint

:       lda newrad
        beq :+
        lda view                ; without the record every place is calculated in the frame itself
        bne :+
        jsr positions
:
        lda mpanel
        beq :++
        lda #0
        sta mpanel
        ldx #13
:       lda pcol
        .repeat 7, LN
        sta $d800+(DIGROW+LN)*40+26,x
        .endrepeat
        sta $d800+(DIGROW+8)*40+26,x
        lda pcol+1
        .repeat 5, LN
        sta $d800+(TEXTROW+LN)*40+TEXTCOL,x
        .endrepeat
        lda pcol+2
        .repeat 3, LN
        sta $d800+(21+LN)*40+26,x
        .endrepeat
        dex
        bpl :-
:       jsr dotext
        jmp donumber

; the speed as a number: 150 rpm at speed 1
donumber:
        lda spd+2
        ldy spd+1
        cmp #$80
        bcc :+
        lda #0                  ; backwards: show the amount
        sec
        sbc spd+1
        tay
        lda #0
        sbc spd+2
:       sta mx
        lda rpmL,y              ; tens and ones
        ldx rpmH,y              ; hundreds
        ldy mx
        beq :+++
:       clc                     ; + 150
        adc #50
        cmp #100
        bcc :+
        sbc #100
        inx
:       inx
        dey
        bne :--
:       stx mx
        ldx #0
:       cmp #10
        bcc :+
        sbc #10
        inx
        bcs :-
:       pha                     ; ones
        txa
        bne :+
        ldy mx
        bne :+
        lda #10                 ; no leading zeros
:       pha                     ; tens
        lda mx
        bne :+
        lda #10
:       ldx #0
        jsr digit
        pla
        ldx #1
        jsr digit
        pla
        ldx #2
digit:  cmp shown,x
        beq dret
        sta shown,x
        sta my
        lda digx,x
        sta mx
        ldy shown,x
        lda dmlo,y
        sta mp
        lda dmhi,y
        sta mp+1
        ldy #0
        .repeat 7, LN
        ldx mx
:       lda (mp),y
        sta SCRA+DIGROW*40+LN*40,x
        iny
        inx
        tya
        and #3
        bne :-
        .endrepeat
dret:   rts

; five lines of text, one letter per frame
dotext: lda mtext
        beq dret
        cmp #$80
        bcs typing
        asl
        tay
        lda texts-2,y
        sta tq
        lda texts-1,y
        sta tq+1
        lda #$80
        sta mtext
        ldx #13                 ; clear
        lda #0
:       .repeat 5, L
        sta SCRB+(TEXTROW+L)*40+TEXTCOL,x
        .endrepeat
        dex
        bpl :-
        ldx #<(SCRB+TEXTROW*40+TEXTCOL)
        stx rp
        ldx #>(SCRB+TEXTROW*40+TEXTCOL)
        stx rp+1
        sta tcol
        lda frame
        sta tdelay
        rts
typing: lda frame
        cmp tdelay
        beq dret
        sta tdelay
        ldy #0
        lda (tq),y
        inc tq
        bne :+
        inc tq+1
:       cmp #$fe
        beq tline
        bcs tend
        ldy tcol
        sta (rp),y
        inc tcol
        rts
tline:  lda rp
        clc
        adc #80
        sta rp
        bcc :+
        inc rp+1
:       lda #0
        sta tcol
        rts
tend:   lda #0
        sta mtext
        rts

; paint the record: ring z, place s: wave[(m * s + k * z) mod 60]
dopaint:
        lda #0
        sta mreq
        lda mpaint              ; which wave: 64 bytes each
        lsr
        lsr
        sta mp+1
        lda mpaint
        ror
        ror
        ror
        and #$c0
        sta mp
        lda #<waves
        clc
        adc mp
        sta mp
        lda #>waves
        adc mp+1
        sta mp+1
        lda #<(P+3*128)
        sta mq
        lda #>(P+3*128)
        sta mq+1
        lda #0
        sta my                  ; phase of the ring
        ldx #9                  ; rings 3 to 11
ploop:  stx mx
        ldy #0
        lda my
        sta t2
:       sty t3
        ldy t2
        lda (mp),y
        ldy t3
        sta (mq),y
        pha
        tya
        ora #0
        clc
        adc #60
        tay
        pla
        sta (mq),y
        lda t2
        clc
        adc mpaint+1
        cmp #60
        bcc :+
        sbc #60
:       sta t2
        ldy t3
        iny
        cpy #60
        bne :--
        lda my
        clc
        adc mpaint+2
        cmp #60
        bcc :+
        sbc #60
:       sta my
        lda mq
        eor #$80
        sta mq
        bmi :+
        inc mq+1
:       ldx mx
        dex
        bne ploop
        rts

; side B: other figures into both banks. 10 angles are stored, the others are these turned by 180 degrees
        .import sideb_copy, xturn
doside: lda #0
        sta mside
        jmp sideb_copy

        .rodata
dbg:    .byte "DBG!"
times12:.repeat 20, I
        .byte I*12
        .endrepeat
digx:   .byte 26, 31, 36
dmlo:   .repeat 11, I
        .byte <(digitmap+28*I)
        .endrepeat
dmhi:   .repeat 11, I
        .byte >(digitmap+28*I)
        .endrepeat

depth:  .byte 11, 11, 11, 6, 6, 4, 4, 14, 14, 14, 14, 3, 3, 3, 3, 13, 13, 1, 1, 1
plus60: .repeat 240, I
        .byte (I+60) .mod 240
        .endrepeat

        .data
t2:     .byte 0
t3:     .byte 0
rampbase:.res 14
rampbuf:.res 32
        .segment "TABLES"
squares:
        .incbin "gen_squares.bin"
sqlo    = squares
sqhi    = sqlo+512
snlo    = sqlo+1024
snhi    = sqlo+1536
; the sprite lists: one is shown, the other one is written; index 0-19 or 128-147
lists:  .res 256
nx      = lists
ny      = lists+20
nc      = lists+40
npu     = lists+60
npl     = lists+80
ords:   .res 256                ; order from top to bottom, for an angle below and above the middle of a sector, twice
oA      = ords
oB      = ords+20
posx:   .res 256
posy:   .res 256
