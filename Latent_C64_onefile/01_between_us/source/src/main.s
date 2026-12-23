; BETWEEN US - Latent, C64 one-file demo 01
; Every raster line of the picture is a badline: it shows line 0 of character row 0 from a screen and a character set
; chosen for that line. One line = one width of a turned vase. See ../plan.md.
        .export start
        .import musicinit, musicplay, script
        .exportzp zscr
        .include "defs.inc"

        .zeropage
sa:     .res 1
sx:     .res 1
sy:     .res 1
busy:   .res 1
mp:     .res 2                  ; mul table row of the morph position
wp:     .res 2                  ; mul table row of the wave amplitude
op:     .res 2                  ; mul table row of the wobble amplitude
wbase:  .res 2                  ; wave shape
phase:  .res 2                  ; 8.8 wave phase
pspd:   .res 2
ophase: .res 2                  ; 8.8 wobble phase
ospd:   .res 2
mpos:   .res 2                  ; 8.8 morph position 0..63
mspd:   .res 2                  ; morph speed; 0 = resting
mdir:   .res 1                  ; 0 = resting at the start of the ramp (t = 0), 1 = resting at the end (t = 63)
wamp:   .res 1
wgoal:  .res 1
oamp:   .res 1
ogoal:  .res 1
tidx:   .res 1                  ; next table entry to rebuild
tdirty: .res 1
req:    .res 1                  ; shape + 1 waiting to be prepared
preprun:.res 1
np:     .res 2                  ; the next shape
cp:     .res 2                  ; the shape we rest in
zscr:   .res 2                  ; script pointer
swait:  .res 1
pgl:    .res 2                  ; glaze being painted
pdst:   .res 2
pleft:  .res 1                  ; groups left
ppace:  .res 1                  ; frames per group
pcnt:   .res 1
pidx:   .res 1
tp:     .res 2                  ; text being written
tfont:  .res 2
tdst:   .res 2
tpx:    .res 1
tcnt:   .res 1
tpace:  .res 1
tdual:  .res 1
tshift: .res 1
trow:   .res 1
tw:     .res 1
tl:     .res 1
tr:     .res 1
tclr:   .res 2
whpos:  .res 2                  ; the wheel's 8.8 position
whspd:  .res 2
whlast: .res 1
tmp:    .res 2
irqt:   .res 2
late:   .res 1
skyreq: .res 1                  ; sky + 1 to unpack
skyon:  .res 1                  ; 0 = the even slots move the lines, 1 = they colour the background
skypend:.res 1                  ; bit 7: change over; bit 0: to what
skypos: .res 2
skyspd: .res 2
flreq:  .res 1                  ; glaze + 1 to load for the flowing glaze
flon:   .res 1
flpos:  .res 2
flspd:  .res 2
tcolreq:.res 1                  ; colours to fill in: bit 7 + colour
darkreq:.res 1
rimreq: .res 1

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
        jsr boot
        cli

; ---------------------------------------------------------------- main program: everything that may take several frames
main:   lda darkreq
        beq :++
        ldx #0
        stx darkreq
        ldx #39
:       sta $d800,x
        dex
        bpl :-
:       lda rimreq
        beq :++
        ldx #0
        stx rimreq
        ldx #39
:       sta $d800+40,x
        dex
        bpl :-
:       lda req
        beq :+
        jsr prepare
:       lda skyreq
        beq :+
        jsr skyfill
:       lda flreq
        beq :+
        jsr flowfill
:       lda pleft
        beq :+
        jsr paint
:       lda tcolreq
        beq :++
        ldx #0
        stx tcolreq
        ldx #39
:       sta $d800+80,x
        sta $d800+120,x
        dex
        bpl :-
:       lda tclr
        ora tclr+1
        beq :+
        jsr textclear
:       lda tcnt
        beq :+
        jsr text
:       lda tdirty
        beq :+
        jsr tables
:       jmp main

; The next shape: rewrite the pair (A, D) so that the resting picture does not change, but the way back leads to the new shape.
prepare:
        ldx req
        dex
        lda shapelo,x
        sta np
        lda shapehi,x
        sta np+1
        lda mdir
        bne atend
        ldy #LINES-1            ; at t = 0 the width is A: only D changes
:       lda (np),y
        clc
        adc #64
        sec
        sbc av,y
        bmi pfar
pnear:  sta dv,y
        dey
        cpy #$ff
        bne :-
        beq pdone
pfar:   cmp #$c0                ; further than the table goes: one end is an empty line, and that end gives way
        lda #0
        bcs pnear
        lda (np),y
        sbc #62                 ; carry is clear: 63
        sta av,y
        lda #127
        bne pnear
atend:  ldy #LINES-1            ; at t = 63 the width is A + D = the shape we rest in
:       lda (cp),y
        clc
        adc #64
        sec
        sbc (np),y
        bmi qfar
        tax
        lda (np),y
qnear:
        sei                     ; the engine must see both or neither
        sta av,y
        txa
        sta dv,y
        cli
        dey
        cpy #$ff
        bne :-
        beq pdone
qfar:   cmp #$c0
        bcc :+
        ldx #0
        lda (np),y
        jmp qnear
:       ldx #127
        lda (cp),y
        sbc #62
        jmp qnear
pdone:  lda np
        sta cp
        lda np+1
        sta cp+1
        lda #0
        sta req
        inc preprun
        rts

; A sky: 256 steps of colour from (colour, count) pairs, written twice, so that it can scroll
skyfill:tax
        lda skylo-1,x
        sta tmp
        lda skyhi-1,x
        sta tmp+1
        ldx #0
        stx irqt
skrun:  ldy irqt
        lda (tmp),y
        pha
        iny
        lda (tmp),y
        iny
        sty irqt
        tay
        pla
:       sta sky,x
        sta sky+256,x
        inx
        beq skdone
        dey
        bne :-
        beq skrun
skdone: stx skyreq
        lda skyon
        bne :+
        lda #$81
        sta skypend
:       rts

flowfill:
        tax
        lda glazelo-1,x
        sta tmp
        lda glazehi-1,x
        sta tmp+1
        ldy #0
        ldx #0
:       lda (tmp),y
        sta fl22,x
        sta fl22+42,x
        iny
        lda (tmp),y
        sta fl23,x
        sta fl23+42,x
        iny
        inx
        cpx #42
        bne :-
        lda #0
        sta flreq
        lda #1
        sta flon
        rts

; wave and wobble tables, 16 entries per call
tables: ldx tidx
        ldy #0
        sty tmp
tloop:  txa
        tay
        lda (wbase),y
        tay
        lda (wp),y
        sta wave,x
        sta wave+256,x
        ldy cosine,x
        lda (op),y
        tay
        lda wobmap,y
        sta wob,x
        sta wob+256,x
        inx
        txa
        and #15
        bne tloop
        stx tidx
        cpx #0
        bne tret
        ldy #0                  ; a full pass is done: one step towards the wanted amplitudes
        lda wamp
        cmp wgoal
        beq :+
        lda wamp
        ldx wgoal
        jsr walk
        sta wamp
        iny
:       lda oamp
        cmp ogoal
        beq wkd
        lda oamp
        ldx ogoal
        jsr walk
        sta oamp
        iny
wkd:    ldx tdirty              ; changed in the middle of the pass: once more
        cpx #2
        bne :+
        iny
:       sty tdirty
        jsr setamp
tret:   rts

walk:   stx tmp                 ; A goes up to 4 steps towards X
        cmp tmp
        bcs :+
        adc #4
        cmp tmp
        bcc wk9
        txa
wk9:    rts
:       sbc #4
        bcc :+
        cmp tmp
        bcs wk9
:       txa
        rts

setamp: ldx wamp
        lda ease,x
        tax
        lda mulhi,x
        sta wp+1
        lda mullo,x
        sta wp
        ldx oamp
        lda mulhi,x
        sta op+1
        lda mullo,x
        sta op
        rts

; one glaze group (4 lines: $D022 and $D023) every ppace frames
paint:  lda pcnt
        bne pret
        lda ppace
        sta pcnt
        ldy pidx
        lda (pgl),y
        ldx #0
        sta (pdst,x)
        iny
        lda (pgl),y
        iny
        sty pidx
        pha
        lda pdst
        clc
        adc #32
        sta tmp
        lda pdst+1
        adc #0
        sta tmp+1
        pla
        sta (tmp,x)
        lda pdst
        clc
        adc #64
        sta pdst
        bcc :+
        inc pdst+1
:       dec pleft
pret:   rts

; ---------------------------------------------------------------- text: proportional letters, 16 lines high, 80 characters
textclear:
        lda tclr
        sta tmp
        lda tclr+1
        sta tmp+1
        ldy #0
        tya
:       sta (tmp),y
        iny
        cpy #160
        bne :-
        lda tclr
        clc
        adc #160
        sta tclr
        bcc :+
        inc tclr+1
:       cmp #<(TEXTCH+640)
        bne :+
        lda tclr+1
        cmp #>(TEXTCH+640)
        bne :+
        lda #0
        sta tclr
        sta tclr+1
:       rts

text:   lda tpace               ; counted down by the interrupt
        bne tx9
        ldy #0
        lda (tp),y
        bne :+
        sta tcnt                ; end of the text
        rts
:       inc tp
        bne :+
        inc tp+1
:       cmp #1                  ; 1 = a rest
        bne :+
        lda #18
        sta tpace
        rts
:       sec
        sbc #32
        tax
        lda fontw,x
        sta tw
        lda fontlo,x
        sta tfont
        lda fonthi,x
        sta tfont+1
        lda tpx
        jsr glyph
        lda tdual
        beq :+
        lda tpx
        clc
        adc tdual
        jsr glyph
:       lda tpx
        clc
        adc tw
        sta tpx
        lda tcnt
        sta tpace
tx9:    rts

glyph:  sta tmp                 ; x position / 2: letters start on even pixels
        lsr
        lsr
        sta tl                  ; column
        lda #0
        sta tdst+1
        lda tl
        asl
        asl
        asl
        rol tdst+1
        asl
        rol tdst+1
        clc
        adc #<TEXTCH
        sta tdst
        lda tdst+1
        adc #>TEXTCH
        sta tdst+1
        lda tmp
        and #3
        sta tshift
        ldy #0
grow:   lda (tfont),y
        beq gskip
        sta tl
        lda #0
        sta tr
        ldx tshift
        beq :++
:       lsr tl
        ror tr
        lsr tl
        ror tr
        dex
        bne :-
:       lda (tdst),y
        ora tl
        sta (tdst),y
        lda tr
        beq gskip
        sty trow
        tya
        ora #16
        tay
        lda (tdst),y
        ora tr
        sta (tdst),y
        ldy trow
gskip:  iny
        cpy #16
        bne grow
        rts

; ---------------------------------------------------------------- interrupts
nmi:    rti

irq1:   sta sa
        stx sx
        sty sy
        lda #<irq2
        sta $fffe
        lda #>irq2
        sta $ffff
        lda #IRQLINE+2          ; two lines later: the main program may have held the interrupt back for some cycles
        sta $d012
        asl $d019
        tsx
        cli
        .repeat 56
        nop
        .endrepeat
:       nop                     ; only after a frame that took too long: wait for the next one
        jmp :-

        .segment "PAGED"
irq2:   txs
        ldx #8
:       dex
        bne :-
        bit $00
        lda $d012
        cmp $d012
        beq :+
:       lda #%10                ; VIC bank 1
        sta $dd00
first18:lda #$00
        sta $d018
        lda #$1c
        sta $d016
bgcol:  lda #0
        sta $d021
        lda kern+11             ; the first lines already have the colours of the first glaze group
        sta $d022
        lda kern+32+11
        sta $d023
        ldx #WAIT1              ; up to the first badline
:       dex
        bne :-
        PADDING
kern:
        .repeat LINES-1, J      ; 20 cycles: all that a line leaves to the processor
        lda #0                  ; width of line J+1 (written by the engine)
        sta $d018
        lda #$18 | ((TOPLINE+1+J) & 7)
        sta $d011
        .if ((J+1) & 3) = 1     ; free slot: colour or horizontal position
        lda #0
        sta $d022
        .elseif ((J+1) & 3) = 3
        lda #0
        sta $d023
        .else
        lda #$1c
        sta $d016
        .endif
        nop
        .endrepeat
        lda #$02                ; the lower picture: bank 3, screen $C000, characters $C800
        sta $d018
        lda #$1b
        sta $d011
        lda #%00
        sta $dd00
        nop
        lda #$1c
        sta $d016
floor:  lda #0
        sta $d021
wcol1:  lda #0
        sta $d022
wcol2:  lda #0
        sta $d023
        lda #<irq1
        sta $fffe
        lda #>irq1
        sta $ffff
        lda #IRQLINE
        sta $d012
        asl $d019
        inc busy
        jsr musicplay
        jsr engine
        jsr events
        inc frame
        bne :+
        inc frame+1
:       lda $d012
        sta endline
        bit $d011
        bpl :+
        lda #1
:       and #1
        lda $d011
        asl
        lda #0
        rol
        sta endline+1
        lda late
        sta dbgfree
        lda preprun
        sta dbgfree+1
        lda endline+1
        bne :+
        lda endline             ; the latest end so far
        cmp #200
        bcs :+
        cmp dbgfree+2
        bcc :+
        sta dbgfree+2
        lda frame
        sta dbgfree+4
        lda frame+1
        sta dbgfree+5
:       dec busy
        beq :+
        inc overrun
:       lda $d019               ; the next picture's interrupt is already waiting: a frame is lost
        and #1
        beq :+
        inc overrun
:       lda sa
        ldx sx
        ldy sy
        rti

        .code
; ---------------------------------------------------------------- the engine: one width per line, every frame
engine: lda mspd                ; move along the ramp
        ora mspd+1
        beq resting
        lda mpos
        clc
        adc mspd
        sta mpos
        lda mpos+1
        adc mspd+1
        cmp #63
        bcc :+
        lda #0                  ; arrived
        sta mspd
        sta mspd+1
        sta mpos
        lda mdir
        eor #1
        sta mdir
        jmp resting
:       sta mpos+1
        tax
        lda ease,x
        ldy mdir
        beq :+
        eor #63
:       jmp setpos
resting:lda #0
        sta mpos+1
        ldx mdir
        beq setpos
        lda #63
setpos: tax
        lda mullo,x
        sta mp
        lda mulhi,x
        sta mp+1
        lda phase
        clc
        adc pspd
        sta phase
        lda phase+1
        adc pspd+1
        sta phase+1
        tax
        clc
        .repeat LINES, I
        ldy dv+I                ; difference of the two shapes
        lda (mp),y              ; times the position
        adc av+I                ; plus the first shape
        adc wave + ((I*3) & 255),x
        tay
        lda tab18 + (I & 1)*256,y
        .if I = 0
        sta first18+1
        .else
        sta kern + (I-1)*16 + 1
        .endif
        .endrepeat
        bit skypend             ; the even slots change their job, all in one frame
        bmi :+
        jmp noswap
:        lda skypend
        and #1
        sta skyon
        tax
        lda slotreg,x
        .repeat LINES/2-1, I
        sta kern + (I*2+1)*16 + 13
        .endrepeat
        lda #0
        sta skypend
noswap: lda skyon
        beq :+
        jmp dosky
:        lda ophase
        clc
        adc ospd
        sta ophase
        lda ophase+1
        adc ospd+1
        sta ophase+1
        tax
        .repeat LINES/2-1, I    ; even lines: horizontal position
        lda wob + ((I*WOBSTEP) & 255),x
        sta kern + (I*2+1)*16 + 11
        .endrepeat
        jmp flow
dosky:  lda skypos
        clc
        adc skyspd
        sta skypos
        lda skypos+1
        adc skyspd+1
        sta skypos+1
        tax
        .repeat LINES/2-1, I    ; even lines: background
        lda sky + 3 + ((I*3) & 255),x
        sta kern + (I*2+1)*16 + 11
        .endrepeat
        lda sky,x
        sta bgcol+1
flow:   lda flon
        bne :+
        rts
:        lda flpos
        clc
        adc flspd
        sta flpos
        lda flpos+1
        adc flspd+1
        bpl :+
        clc
        adc #42
:       cmp #42
        bcc :+
        sbc #42
:       sta flpos+1
        tax
        .repeat 42, I           ; odd lines: glaze
        lda fl22+I,x
        sta kern + I*64 + 11
        lda fl23+I,x
        sta kern + I*64 + 32 + 11
        .endrepeat
noflow: rts

        .include "events.inc"
        .include "boot.inc"

        .segment "VASE"
        .incbin "gen_bank1.bin"

        .segment "HI"
tab18:  .incbin "gen_tab.bin"
wavesrc:.incbin "gen_waves.bin"
cosine  = wavesrc + 3*256
wobmap: .incbin "gen_wob.bin"
shapes: .incbin "gen_shapes.bin"
ease:   .incbin "gen_ease.bin"

        .rodata
slotreg:.byte $16, $21
shapelo:.repeat NSHAPES, I
        .byte <(shapes + I*LINES)
        .endrepeat
shapehi:.repeat NSHAPES, I
        .byte >(shapes + I*LINES)
        .endrepeat
mullo:  .repeat 64, I
        .if I = 63
        .byte <mullast
        .else
        .byte <(mul + I*128)
        .endif
        .endrepeat
mulhi:  .repeat 64, I
        .if I = 63
        .byte >mullast
        .else
        .byte >(mul + I*128)
        .endif
        .endrepeat

        .segment "BUFFERS"
wave:   .res 512, 64
wob:    .res 512, $1c
mullast:.res 128                ; the last row of the mul table: its place would reach the interrupt vectors
        .res 128
av:     .res 256, 0
dv:     .res 256, 64
sky:    .res 512, 0
fl22:   .res 128, 0
fl23:   .res 128, 0

        .segment "MUL"
mul:    .res 63*128
