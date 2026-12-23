; OUTSIDE - Latent, C64 one-file demo 02. The BASIC cursor finds out that the border is not the end of the world.
; One raster program per frame (gen_beams.s, made by tools/beam.py) runs on lines 15 to 277 and can open the side border on
; every line. All other work has the lines without picture. See ../plan.md.
        .export start
        .exportzp p_moon, p_st1, p_st2
        .import runwin, runfin, win_bgl, win_bgh, fin_bgl, fin_bgh, win_opl, win_oph, win_opv
        .import win_d10a, win_d10b, fin_d10a, fin_d10b, win_farcol, fin_farcol, win_d11
        .import pal_night, pal_deep, pal_dawn1, pal_dawn2
        .import script, way, animlo, animhi, FALLSEG, cellorder, cellcount, lampl, lamph, lampc
        .import musicinit, musicplay
        .include "gen_const.inc"
frame   = $0344
overrun = $0346
endline = $0348
maxline = $034a
FLOOR   = 229
WAIT    = 109                    ; cycles; the sprites of line 16 then stop the processor and set the pace
        .macro WAITW
        .if WAIT & 1
        bit $00
        .repeat (WAIT-3)/2
        nop
        .endrepeat
        .else
        .repeat WAIT/2
        nop
        .endrepeat
        .endif
        .endmacro

        .zeropage
idle:   .res 1                  ; $02: read by the raster code to waste time
p:      .res 2
ix:     .res 2
fig:    .res 2                  ; the figure's way
fx:     .res 3                  ; x 16.8, y 8.8
fy:     .res 2
vx:     .res 3
vy:     .res 2
ay:     .res 2
dur:    .res 1
anim:   .res 1
ap:     .res 2
astep:  .res 1
acnt:   .res 1
falling:.res 1
zs:     .res 2                  ; script
swait:  .res 1
mode:   .res 1                  ; 0 = the window, 1 = the landscape
msb:    .res 1
flf:    .res 2                  ; the floor: line it has reached 8.8, speed
flv:    .res 2
flc:    .res 1
flon:   .res 1
tpf:    .res 2
tpv:    .res 2
tpc:    .res 1
tpon:   .res 1
dlo:    .res 2                  ; the door: lines that are open, and how far it shall go
dhi:    .res 2
dglo:   .res 2
dghi:   .res 2
don:    .res 1
rcp:    .res 2                  ; the window moves away
rcn:    .res 2
rcon:   .res 1
palp:   .res 2                  ; new colours outside
palo:   .res 2
paln:   .res 1
pals:   .res 1
lon:    .res 1                  ; lamps: next one, on or off
lidx:   .res 1
ps4:    .res 1
bg14:   .res 1
p_moon: .res 1
p_st1:  .res 1
p_st2:  .res 1
n:      .res 1

        .segment "BASIC"
        .word next, 10
        .byte $9e, "2061", 0
next:   .word 0

        .code
start:  sei
        lda $d6                 ; the row of the real cursor
        pha
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #$33                ; character ROM
        sta $01
        ldx #0
:       lda $d000,x             ; the letters of the machine this runs on
        sta $4800,x
        lda $d100,x
        sta $4900,x
        inx
        bne :-
        ldy #15                 ; the 16 letters of the last line, for the landscape
let1:   lda letters,y
        tax
        tya
        pha
        asl
        asl
        asl
        clc
        adc #<($5000+240*8)
        sta p
        lda #>($5000+240*8)
        sta p+1
        ldy #7
let2:   txa
        pha
        lda #0
        sta p+3
        pla
        asl
        asl
        rol p+3
        asl
        rol p+3
        sta p+2
        lda p+3
        ora #$d0
        sta p+3
        lda (p+2),y
        sta (p),y
        dey
        bpl let2
        pla
        tay
        dey
        bpl let1
        lda #$35
        sta $01
        ldx #NGLYPH-1
:       lda glyphs,x
        sta $4800+27*8,x
        dex
        bpl :-
        lda #$ff                ; character 0: a full block, for reversed characters
        ldx #7
:       sta $4800,x
        dex
        bpl :-
        ldx #0
scopy:  lda $0400,x
        jsr conv
        sta $4000,x
        lda $0500,x
        jsr conv
        sta $4100,x
        lda $0600,x
        jsr conv
        sta $4200,x
        cpx #$e8
        bcs :+
        lda $0700,x
        jsr conv
        sta $4300,x
:       lda #SOLID
        sta $4400,x
        sta $4500,x
        sta $4600,x
        cpx #$e8
        bcs :+
        sta $4700,x
:       inx
        bne scopy
        ldx #24
col39:  lda rowl,x
        clc
        adc #39
        sta p
        lda rowh,x
        adc #<(.hibyte(finscr) - $40)
        sta p+1
        ldy #0
        lda (p),y
        pha
        lda p+1
        sec
        sbc #<(.hibyte(finscr) - $44)
        sta p+1
        pla
        sta (p),y
        dex
        bpl col39
        lda #0
        ldx #idle
:       sta $00,x
        inx
        bne :-
        tax
:       sta $0200,x
        inx
        bne :-
        pla                     ; the figure stands where the cursor was
        cmp #25
        bcc :+
        lda #12
:       asl
        asl
        asl
        clc
        adc #41
        sta fy+1
        pha
        lda #16
        sta fx+1
        lda #<way
        sta fig
        lda #>way
        sta fig+1
        lda #<script
        sta zs
        lda #>script
        sta zs+1
        lda script
        sta swait
        lda #P_EMPTY
        sta p_moon
        sta p_st1
        sta p_st2
        sta ps4
        lda #14
        sta bg14
        lda #$ff
        sta anim
        ldx #15
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        jsr musicinit
        pla
        tax                     ; the letter under the cursor is not needed any more
:       bit $d011               ; the change falls between two pictures
        bmi :-
:       bit $d011
        bpl :-
:       lda $d012
        cmp #48
        bcc :-
        lda #%10
        sta $dd00
        lda #$02
        sta $d018
        lda #$5b
        sta $d011
        lda #$c8
        sta $d016
        lda #14
        sta $d020
        sta $d021
        lda #6
        sta $d022
        lda #0
        sta $d023
        sta $d017
        sta $d01b
        sta $d01c
        lda #14
        sta $d02b
        ldx #0
:       sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $daf0,x
        inx
        bne :-
        lda #$7e
        sta $d015
        jsr regs
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #FIRST-5
        sta $d012
        lda #$5b
        sta $d011
        lda #1
        sta $d01a
        asl $d019
        cli
:       jmp :-
dbg:    .byte "DBG!",0,0,0,0,0,0,0,0,0,0,0,0

conv:   bmi cinv                ; the first 64 characters, on the window's blue; reversed ones become a block
        cmp #64
        bcs :+
        cmp #0
        beq :+
        ora #64
        rts
:       lda #32+64
        rts
cinv:   and #$7f
        cmp #32
        bne :-
        lda #64
        rts

nmi:    rti
irq1:   pha
        lda #<irq2
        sta $fffe
        lda #>irq2
        sta $ffff
        lda #FIRST-3
        sta $d012
        asl $d019
        tsx
        cli
        .repeat 60
        nop
        .endrepeat
:       jmp :-

        .segment "PAGED"
irq2:   txs
        ldx #8
:       dex
        bne :-
        bit $00
        lda $d012
        cmp $d012
        beq :+
:       lda mode
        bne fin
        ldx #$c0
        ldy #$c8
        bit $00
        WAITW
        jsr runwin
        jmp blank
fin:    ldx #$d0
        ldy #$d8
        nop
        WAITW
        jsr runfin
        jmp blank

        .code
blank:  lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #FIRST-5
        sta $d012
        asl $d019
        jsr musicplay
        jsr figure
:       lda $d011               ; a position below 27 also matches 256 lines further down: wait until those are over
        bpl :+
        lda $d012
        cmp #288-256
        bcc :-
:       jsr regs
        jsr events
        lda flon
        beq :+
        jsr dofloor
:       lda tpon
        beq :+
        jsr dotop
:       lda don
        beq :+
        jsr dodoor
:       lda rcon
        beq :+
        jsr dorecede
:       lda paln+0
        ora paln
        beq :+
        jsr dopal
:       lda lidx
        beq :+
        jsr dolamps
:       inc frame
        bne :+
        inc frame+1
:       lda $d011
        asl
        lda $d012
        sta endline
        lda #0
        rol
        sta endline+1
        bne :+
        lda endline             ; after line 311: how far into the next picture?
        cmp maxline
        bcc :+
        sta maxline
:       lda $d019
        and #1
        beq :+
        inc overrun
:       pla
        rti

; the registers that the raster program has moved on
regs:   lda #25
        sta $d007
        sta $d00b
        lda #18
        sta $d003
        lda #26
        sta $d005
        lda #MOONY
        sta $d00d
        lda #480-256
        sta $d006
        lda #344-256
        sta $d00a
        lda #26
        sta $d002
        lda #210
        sta $d004
        lda #MOONX
        sta $d00c
        lda #7
        sta $d02d
        lda #1
        sta $d028
        sta $d029
        lda #0
        sta $d02a
        sta $d02c
        lda #%00101110
        sta $d01d
        lda bg14
        sta $d021
        lda mode
        bne :+
        lda #14
        sta $d020
        .macro PTRS scr
        lda #P_S3
        sta scr+$3fb
        lda #P_S5
        sta scr+$3fd
        lda ps4
        sta scr+$3fc
        lda p_st1
        sta scr+$3f9
        lda p_st2
        sta scr+$3fa
        lda p_moon
        sta scr+$3fe
        .endmacro
        PTRS $4000
        lda #%00101000
        ora msb
        sta $d010
        ora #%01000000
        sta win_d10a
        lda #MSB_BOT
        ora msb
        sta win_d10b
        jmp :++
:       PTRS $4400
        lda #%00101000
        ora msb
        sta $d010
        ora #%01000000
        sta fin_d10a
        lda #MSB_BOT
        ora msb
        sta fin_d10b
:       lda fx+1
        sta $d008
        lda fy+1
        sta $d009
        rts

; ---------------------------------------------------------------- the figure
figure: lda dur
        beq fnext
        jmp fgo
fnext:  ldy #0
        lda (fig),y
        bne :+
        jmp fani                ; the way is over: stay
:       cmp #255
        bne :+
        iny                     ; an exact position
        lda (fig),y
        sta fx+1
        iny
        lda (fig),y
        sta fx+2
        iny
        lda (fig),y
        sta fy+1
        lda #0
        sta fx
        sta fy
        sta falling
        jsr fskip
        jmp fnext
:       sta dur
        lda fig
        cmp #<FALLSEG
        bne :+
        lda fig+1
        cmp #>FALLSEG
        bne :+
        inc falling
:       iny
        lda (fig),y
        sta vx
        iny
        lda (fig),y
        sta vx+1
        ldx #0
        cmp #$80
        bcc :+
        dex
:       stx vx+2
        iny
        lda (fig),y
        sta vy
        iny
        lda (fig),y
        sta vy+1
        iny
        lda (fig),y
        sta ay
        lda #0
        sta ay+1
        asl ay                  ; in 1/64 pixels
        rol ay+1
        asl ay
        rol ay+1
        iny
        lda (fig),y
        cmp anim
        beq :+
        sta anim
        tax
        lda animlo,x
        sta ap
        lda animhi,x
        sta ap+1
        lda #1
        sta astep
        ldy #0
        lda (ap),y
        sta acnt
:       jsr fskip
fgo:    dec dur
        clc
        lda fx
        adc vx
        sta fx
        lda fx+1
        adc vx+1
        sta fx+1
        lda fx+2
        adc vx+2
        sta fx+2
        lda falling             ; the first fall starts where the real cursor was
        beq :+
        lda #$90
        sta ay
        lda #0
        sta ay+1
:       clc
        lda fy
        adc vy
        sta fy
        lda fy+1
        adc vy+1
        sta fy+1
        clc
        lda vy
        adc ay
        sta vy
        lda vy+1
        adc ay+1
        sta vy+1
        lda falling
        beq fani
        lda fy+1
        cmp #FLOOR
        bcc fani
        lda #FLOOR
        sta fy+1
fani:   lda fx+2
        and #1
        beq :+
        lda #$10
:       sta msb
        ldy astep
        lda (ap),y
        bne :+
        ldy #1
        sty astep
        lda (ap),y
:       sta ps4
        dec acnt
        bne :+
        inc astep
        ldy #0
        lda (ap),y
        sta acnt
:       rts
fskip:  lda fig
        clc
        adc #7
        sta fig
        bcc :+
        inc fig+1
:       rts

; ---------------------------------------------------------------- the script: [frames to wait] [command] [parameters]
events: lda swait
        beq ego
        dec swait
        rts
ego:    ldy #1
        lda (zs),y
        cmp #255
        beq elong
        asl
        tax
        lda cmds+1,x
        pha
        lda cmds,x
        pha
        iny
        lda (zs),y
        rts
elong:  lda #2
enext:  clc                     ; A = length of the command
        adc zs
        sta zs
        bcc :+
        inc zs+1
:       ldy #0
        lda (zs),y
        sta swait
        beq ego
        dec swait
        rts
cmds:   .word c_end-1, c_poke-1, c_floor-1, c_top-1, c_door-1, c_switch-1, c_recede-1, c_pal-1, c_lamps-1, c_clear-1
c_end:  lda #250
        sta swait
        rts
c_poke: sta p
        iny
        lda (zs),y
        sta p+1
        iny
        lda (zs),y
        ldy #0
        sta (p),y
        lda #5
        bne enext
c_floor:lda #$53                ; the border stays open below line 250 ...
        sta win_d11
        lda #251-FIRST            ; ... and shows light blue that falls down
        sta flc
        sta flf+1
        lda #$40
        sta flv
        inc flon
        lda #2
        jmp enext
c_top:  lda #50-FIRST
        sta tpc
        sta tpf+1
        lda #$40
        sta tpv
        inc tpon
        lda #2
        jmp enext
c_door: sta dglo                ; opens up to this line (counted from FIRST); $ff in the next byte: then down to the ground as well
        iny
        lda (zs),y
        sta dghi
        lda don
        bne :+
        lda #251-FIRST
        sta dlo
        sta dhi
        lda #0
        sta dhi+1
        inc don
:       lda #4
        jmp enext
c_switch:
        inc mode
        lda #$14
        sta $d018
        lda #$1b
        sta $d011
        lda #$d8
        sta $d016
        lda #FARCOL
        sta $d022
        lda #0
        sta bg14
        sta $d020
        lda #2
        jmp enext
c_recede:
        lda #<cellorder
        sta rcp
        lda #>cellorder
        sta rcp+1
        lda #<cellcount
        sta rcn
        lda #>cellcount
        sta rcn+1
        inc rcon
        lda #2
        jmp enext
c_pal:  tax
        lda palsl,x
        sta palp
        lda palsh,x
        sta palp+1
        iny
        lda (zs),y
        sta pals
        lda #0
        sta palo
        sta palo+1
        lda #1
        sta paln
        lda #4
        jmp enext
c_lamps:sta lon
        lda #NLAMPS*2+1
        sta lidx
        lda #3
        jmp enext
c_clear:tax
        lda rowl,x
        sta p
        lda rowh,x
        sta p+1
        ldy #38                 ; 39 columns: the last one may already be outside
        lda #32+64
:       sta (p),y
        dey
        sta (p),y
        dey
        sta (p),y
        dey
        bpl :-
        lda #3
        jmp enext

; ---------------------------------------------------------------- the walls
; colour of the world outside on line ix (counted from FIRST), first raster program
bgnight:ldy ix
        lda ix+1
        bne :+
        lda win_bgl,y
        sta p
        lda win_bgh,y
        sta p+1
        lda pal_night,y
        jmp :++
:       lda win_bgl+256,y
        sta p
        lda win_bgh+256,y
        sta p+1
        lda pal_night+256,y
:       ldy #0
        sta (p),y
        rts

dofloor:lda flv                 ; the light blue falls faster and faster
        clc
        adc #$14
        sta flv
        bcc :+
        inc flv+1
:       lda flf
        clc
        adc flv
        sta flf
        lda flf+1
        adc flv+1
        bcc :+
        lda #$ff
:       sta flf+1
fl1:    lda flc                 ; lines are counted from FIRST and go beyond 255
        cmp #LAST+1-FIRST-256
        beq fldone
        cmp #251-FIRST
        bcs :+
        ldx flf+1               ; beyond 255 the speed is high: 3 lines per frame
        dec idle+0
        lda idle
        and #3
        beq flret
        jmp flput
:       ldx flf+1
        cpx #$ff
        beq flput
        cmp flf+1
        bcs flret
flput:  lda flc
        sta ix
        ldx #0
        cmp #251-FIRST
        bcs :+
        inx
:       stx ix+1
        jsr bgnight
        inc flc
        jmp fl1
fldone: lda #0                  ; the ground below the last line
        sta flon
flret:  rts

dotop:  lda tpv
        clc
        adc #$14
        sta tpv
        bcc :+
        inc tpv+1
:       lda tpf
        sec
        sbc tpv
        sta tpf
        lda tpf+1
        sbc tpv+1
        bcs :+
        lda #0
:       sta tpf+1
tp1:    lda tpc
        cmp tpf+1
        beq :+
        bcc :+
        sta ix
        lda #0
        sta ix+1
        jsr bgnight
        dec tpc
        jmp tp1
:       lda tpc
        bne :+
        lda #0
        sta bg14
        sta tpon
:       rts

dodoor: lda #8                  ; 8 lines per frame
        sta n
        lda dlo
        cmp dglo
        beq ddown
dd1:    dec dlo
        lda dlo
        sta ix
        lda #0
        sta ix+1
        jsr opline
        lda dlo
        cmp dglo
        beq :+
        dec n
        bne dd1
:       lda dlo                 ; column 39 now belongs to the outside: the open border takes its background from the last character
        sec
        sbc #51-FIRST
        bcc ddret
        lsr
        lsr
        lsr
        tax
        lda rowl,x
        sta p
        lda rowh,x
        sta p+1
        ldy #39
        lda c39,x
        sta (p),y
        lda p+1
        clc
        adc #$98
        sta p+1
        lda #0
        sta (p),y
ddret:  rts
ddown:  lda dghi
        beq ddret
dd2:    lda dhi+1
        beq :+
        lda dhi
        cmp #<(LAST+1-FIRST)
        bcs ddret
:       lda dhi
        sta ix
        lda dhi+1
        sta ix+1
        jsr opline
        inc dhi
        bne :+
        inc dhi+1
:       dec n
        bne dd2
        rts
opline: ldy ix
        lda ix+1
        bne :+
        lda win_opl,y
        sta p
        lda win_oph,y
        sta p+1
        lda win_opv,y
        jmp :++
:       lda win_opl+256,y
        sta p
        lda win_oph+256,y
        sta p+1
        lda win_opv+256,y
:       ldy #0
        sta (p),y
        rts

; ---------------------------------------------------------------- the window moves away: some cells per frame
dorecede:
        ldy #0
        lda (rcn),y
        beq rcend
        sta n
        inc rcn
        bne rc1
        inc rcn+1
rc1:    dec n
        beq rcret
        ldy #0
        lda (rcp),y
        sta p
        sta ix
        iny
        lda (rcp),y
        tax
        lda rcp
        clc
        adc #2
        sta rcp
        bcc :+
        inc rcp+1
:       txa                     ; character
        clc
        adc #>finscr
        sta p+1
        ldy #0
        lda (p),y
        pha
        txa
        clc
        adc #$44
        sta p+1
        pla
        sta (p),y
        txa                     ; colour
        clc
        adc #>finram
        sta p+1
        lda (p),y
        pha
        txa
        clc
        adc #$d8
        sta p+1
        pla
        sta (p),y
        jmp rc1
rcend:  sta rcon
rcret:  rts

; ---------------------------------------------------------------- new colours outside: line by line, scattered
dopal:  lda pals
        sta n
dp1:    ldy palo
        lda palo+1
        bne :+
        lda fin_bgl,y
        sta p
        lda fin_bgh,y
        sta p+1
        lda (palp),y
        jmp :++
:       lda fin_bgl+256,y
        sta p
        lda fin_bgh+256,y
        sta p+1
        inc palp+1
        lda (palp),y
        dec palp+1
:       ldy #0
        sta (p),y
        lda (palp),y
        sta bg14
        lda palo                ; 75 is prime to 262: every line gets its turn
        clc
        adc #75
        sta palo
        bcc :+
        inc palo+1
:       lda palo+1
        beq :+
        lda palo
        cmp #<NLINES
        bcc :+
        sbc #<NLINES
        sta palo
        lda #0
        sta palo+1
:       lda palo
        ora palo+1
        beq dpend
        dec n
        bne dp1
        rts
dpend:  sta paln
        rts

dolamps:lda #7
        sta n
:       ldx lidx
        lda lampl-1,x
        sta p
        lda lamph-1,x
        sta p+1
        lda #8
        ldy lon
        beq :+
        lda lampc-1,x
:       ldy #0
        sta (p),y
        dec lidx
        beq :+
        dec n
        bne :--
:       rts

        .import letters, c39, glyphs
        .rodata
palsl:  .byte <pal_night, <pal_dawn1, <pal_dawn2, <pal_deep
palsh:  .byte >pal_night, >pal_dawn1, >pal_dawn2, >pal_deep
rowl:   .repeat 25, I
        .byte <($4000 + I*40)
        .endrepeat
rowh:   .repeat 25, I
        .byte >($4000 + I*40)
        .endrepeat
        .segment "PAGES"
finscr: .incbin "gen_screen.bin"
        .res 24
finram: .incbin "gen_ram.bin"
        .res 24

        .segment "VIC"
        .res $1000
        .incbin "gen_chars.bin"
        .incbin "gen_sprites.bin"
