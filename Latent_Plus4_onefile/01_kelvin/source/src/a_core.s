; KELVIN, a demo for the Commodore Plus/4 by Latent, 2026
; The resident part: start, interrupts, loader, thermometer.
        .include "core.inc"
        .export start
        .import script, music, musicinit, decrunch, rodeff, rodirq
        .export get_crunched_byte, seteff, settemp

dbgf    = $0344                 ; debug block: "DBG!", frame, overruns, last raster line of the work

        .zeropage
fr:     .res 2                  ; frames since the music started
evec:   .res 2                  ; the effect: called once per frame, may take until the next one
ivec:   .res 2                  ; the raster interrupt's routine
tgt:    .res 2                  ; thermometer: where it runs to
tmp:    .res 2                  ;              what it shows
busy:   .res 1
z0:     .res 1                  ; free for effects
z1:     .res 1
z2:     .res 1
z3:     .res 1
z4:     .res 1
z5:     .res 1
z6:     .res 1
z7:     .res 1
z8:     .res 1
z9:     .res 1
capp:   .res 2                  ; caption: text, column, wait
capx:   .res 1
hp:     .res 2
hd:     .res 2
hn:     .res 2
hi_:    .res 1
capclr: .res 1

        .segment "BASIC"        ; 10 SYS4109
        .word next
        .word 10
        .byte $9e, "4109", 0
next:   .word 0

        .code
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
        sta $ff11
        ldx #2
:       sta $00,x
        inx
        bne :-
        lda #$ff
        sta $ff0c
        sta $ff0d
        lda #0
        jsr hueconst            ; all cells black
        ldx #3
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        lda #0
        ldx #11
:       sta $0344,x
        dex
        bpl :-
        jsr musicinit
        lda #<nothing
        sta evec
        lda #>nothing
        sta evec+1
        lda #<frameirq
        sta ivec
        lda #>frameirq
        sta ivec+1
        lda #3
        sta tgt
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$08                ; bitmap at $2000, from RAM
        sta $ff12
        lda #$08
        sta $ff14
        sta $ff07
        lda #0
        sta $ff13
        lda #FRAMELINE
        sta $ff0b
        lda #2
        sta $ff0a
        sta $ff09
        cli
        jsr clearhud
        lda #$3b                ; bitmap on
        sta $ff06
        jmp script

dbg:    .byte "DBG!"
nothing: rts

; ---------------------------------------------------------------- interrupts
irq:    pha
        txa
        pha
        tya
        pha
        lda $ff09
        sta $ff09
        jmp (ivec)

frameirq:
        inc fr
        bne :+
        inc fr+1
:       inc dbgf
        bne :+
        inc dbgf+1
:       jsr music
        jsr hud
        lda evec+1              ; the bar needs its raster routine, also when a frame is late
        cmp #>rodeff
        bne :+
        lda evec
        cmp #<rodeff
        bne :+
        lda #0
        sta $ff0b
        lda #<rodirq
        sta ivec
        lda #>rodirq
        sta ivec+1
:       lda busy
        beq :+
        inc dbgf+2              ; the effect of the last frame still runs: leave this one out
        jmp irqexit
:       inc busy
        cli
        jsr effect
        lda $ff1d
        sta dbgf+4
        lda $ff1c
        and #1
        sta dbgf+5
        dec busy
irqexit:
        pla
        tay
        pla
        tax
        pla
        rti
effect: jmp (evec)

; ---------------------------------------------------------------- script helpers
waitfr: sta wl+1                ; A/X: frame number
        stx wh+1
wfl:     lda fr+1
wh:     cmp #0
        bcc wfl
        bne wfr
        lda fr
wl:     cmp #0
        bcc wfl
wfr:     rts

depack: sta gb+1                ; A/X: end of the packed data
        stx gb+2
        jmp decrunch
get_crunched_byte:
        lda gb+1
        bne :+
        dec gb+2
:       dec gb+1
gb:     lda $ffff
        rts

matfill:                        ; A into the 960 luminances
        ldx #240
:       sta COLOUR-1,x
        sta COLOUR+239,x
        sta COLOUR+479,x
        sta COLOUR+719,x
        dex
        bne :-
        rts
hueconst:                       ; A into the 960 hues
        ldx #240
:       sta COLOUR+$3ff,x
        sta COLOUR+$400+239,x
        sta COLOUR+$400+479,x
        sta COLOUR+$400+719,x
        dex
        bne :-
        rts

; ---------------------------------------------------------------- thermometer and caption, in the lowest row
clearhud:
        ldx #0
        txa
:       sta BMP1+HUDROW*320,x
        inx
        bne :-
:       sta BMP1+HUDROW*320+256,x
        inx
        cpx #64
        bne :-
        ldx #39
:       lda #$05
        sta COLOUR+HUDROW*40,x
        lda #$10
        sta COLOUR+$400+HUDROW*40,x
        dex
        bpl :-
        ldy #38
        lda #11                 ; K
        jsr char
        lda #0
        sta tmp
        sta tmp+1
        rts
settemp: sta tgt
        stx tgt+1
        rts
seteff: sei
        sta evec
        stx evec+1
        cli
        rts

setcap: sei                     ; A/X: text, ends with $FF
        sta capp
        stx capp+1
        lda #0
        sta capx
        lda #31
        sta capclr
        cli
        rts

; character A into column Y of the lowest row
char:   sta hp
        lda #0
        asl hp
        asl hp
        rol
        asl hp
        rol
        sta hp+1
        lda hp
        clc
        adc #<font
        sta hp
        lda hp+1
        adc #>font
        sta hp+1
        tya
        asl
        asl
        asl
        sta hd
        lda #>(BMP1+HUDROW*320)
        sta hd+1
        cpy #32
        bcc :+
        inc hd+1
:       ldy #7
:       lda (hp),y
        sta (hd),y
        dey
        bpl :-
        rts

hud:    lda capclr              ; first wipe the old caption, two columns per frame, then write the new one
        beq @type
        dec capclr
        ldy capclr
        lda #0
        jsr char
        lda capclr
        jmp @num
@type:  lda capp+1
        beq @num
        lda fr
        and #1
        bne @num
        ldy capx
        lda (capp),y
        bpl :+
        lda #0
        sta capp+1
        beq @num
:       iny
        sty capx
        jsr char
@num:   lda fr                  ; every other frame
        and #1
        bne :+
        rts
:
        ; tmp moves an eighth of the way to tgt, at least by one
        lda tgt
        sec
        sbc tmp
        sta hn
        lda tgt+1
        sbc tmp+1
        sta hn+1
        ora hn
        beq @done
        lda hn+1
        bmi @down
        ldx #4
:       lsr hn+1
        ror hn
        dex
        bne :-
        inc hn
        jmp @add
@down:  ldx #4
:       sec
        ror hn+1
        ror hn
        dex
        bne :-
@add:   lda tmp
        clc
        adc hn
        sta tmp
        sta hn
        lda tmp+1
        adc hn+1
        sta tmp+1
        sta hn+1
        ldy #34                 ; four digits, no zeros in front
        ldx #0
        stx hi_
@dig:   lda #0
        sta z_c
@sub:   lda hn
        sec
        sbc p10l,x
        tay
        lda hn+1
        sbc p10h,x
        bcc @out
        sta hn+1
        sty hn
        inc z_c
        bne @sub
@out:   lda z_c
        ora hi_
        sta hi_
        bne :+
        cpx #3
        beq :+
        lda #0
        beq @put
:       lda z_c
        clc
        adc #27                 ; '0'
@put:   stx z_x
        pha
        txa
        clc
        adc #33
        tay
        pla
        jsr char
        ldx z_x
        inx
        cpx #4
        bne @dig
@done:  rts
p10l:   .byte <1000, 100, 10, 1
p10h:   .byte >1000, 0, 0, 0
z_c:    .byte 0
z_x:    .byte 0

        .rodata
font:   .incbin "../gen/font.bin"

