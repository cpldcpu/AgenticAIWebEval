; NOBODY - Latent, C64 one-file demo 04. A neural network that invents people, live on a 6502.
; 32 numbers -> 96 -> 207 -> 48 x 48 brightness values, 72,000 weights. There is no picture of a face in this file.
        .export start
        .include "gen_adr.inc"
frame   = $0344
glides  = $0346                 ; how many faces are finished
late    = $0347                 ; an interrupt took longer than a frame
passes  = $034a                 ; of the glide that is running
begin   = $0200                 ; 208 levels at the start of the glide
QE      = $0370                 ; 72 coarse sums, even places
QO      = $03B8
VARS    = $0400
ul      = VARS                  ; 96 sums of layer 1
uh      = VARS+96
al      = VARS+192              ; 208 sums of layer 2: 104 even units, then 104 odd ones
ah      = al+208
hl      = ah+208                ; 96 levels of layer 1
cur     = $0700                 ; 208 levels of the patches now shown
goal_   = al                    ; when layer 2 is done: the level that each patch shall reach
ntime   = ah                    ; and when its next step is due

        .zeropage
zcur:   .res 32                 ; the person
j:      .res 1
i:      .res 1
lv:     .res 1
nact:   .res 1
lx:     .res 1
ly:     .res 1
p:      .res 2
t:      .res 1
unit:   .res 1
gx:     .res 1
gy:     .res 1
pos:    .res 1
cr:     .res 2
qa:     .res 24
px:     .res 1
now:    .res 1
drow:   .res 1
qrow:   .res 1
from:   .res 1
xs:     .res 1
ndraw:  .res 1
tstep:  .res 1                  ; pace of the glide
rpass:  .res 1
hide:   .res 1                  ; 1 = nothing is drawn
qpend:  .res 1                  ; a question waits
sidx:   .res 1
line:   .res 1
len:    .res 1
first:  .res 1
col:    .res 1
dark:   .res 1
oval:   .res 1
who:    .res 1
smiles: .res 1
males:  .res 1
until:  .res 2
rnd:    .res 2
joy:    .res 1                  ; interrupt
tnow:   .res 2                  ; brightness of the two lines, now and wanted
tgoal:  .res 2
bgoal:  .res 2                  ; sound: goal and state of bass and pad
bnow:   .res 2
pgoal:  .res 2
pnow:   .res 2
mnew:   .res 8
mel:    .res 8
mt:     .res 1
mpart:  .res 1
mpos:   .res 1
mtick:  .res 1
cutoff: .res 1
cutgoal:.res 1
vol:    .res 1
volgoal:.res 1

        .segment "BASIC"
        .word nx, 10
        .byte $9e, "2061", 0
nx:     .word 0
        .segment "DA"
        .incbin "gen_a.bin"
        .segment "DB"
        .incbin "gen_b.bin"
        .segment "DE"
        .incbin "gen_b2.bin"
        .segment "DC"
        .incbin "gen_c.bin"
        .segment "DD"
        .incbin "gen_d.bin"

        .code
start:  sei
        ldx #$ff
        txs
        jmp init
; ---- the story
story:  lda #60
        jsr wait
        inc mpart               ; the bass begins
        jsr ask
        lda #0
        jsr face
        jsr think
        jsr goals
        jsr sound
        jsr hidden
        ldx #2                  ; the first one comes out of the dark
        stx mpart
        jsr fadein
        lda #50
        jsr wait
        jsr answer
        lda #0
        jsr mark
people: inc sidx
        lda sidx
        jsr face
        jsr think               ; the next one is thought up while this one still looks at you
        jsr goals
        jsr rest
        jsr quiet
        jsr sound
        lda #1
        sta qpend
        jsr glide_
        inc glides
        lda #25
        jsr wait
        jsr answer
        lda #0
        jsr mark
        lda sidx
        cmp #7
        bne people
        jsr rest
        lda #40
        jsr wait
        jsr quiet
        lda #1                  ; everybody has gone
        sta mpart
        jsr fadeout
        ldx #207
:       lda cur,x
        sta begin,x
        lda #0
        sta goal_,x
        jsr due
        dex
        cpx #$ff
        bne :-
        jsr hidden
        inc oval
        jsr ovalin
        inc sidx
        jsr ask
        lda #90
        jsr wait
        jsr answer
idle:   jsr random              ; until somebody comes
        lda joy
        beq idle
        jsr quiet
        jsr fadeout
        lda #0
        sta oval
        jsr stranger
        jsr think
        jsr goals
        jsr sound
        jsr hidden
        lda #2
        sta mpart
        jsr fadein
        inc sidx                ; what the joystick does
        jsr ask
        jsr answer
        lda #1
        jsr mark
play:   jsr random
        lda frame+1
        cmp until+1
        bne :+
        jsr quiet               ; (after some seconds the help goes away)
:       lda joy
        beq play
        lsr
        bcs pup
        lsr
        bcs pdown
        lsr
        bcs pleft
        lsr
        bcs pright
        jsr stranger            ; button: somebody else
        ldx #2
        ldy #2
        bne pgo
pdown:  ldy #$ff
        .byte $2c
pup:    ldy #0
        ldx #0
        beq padd
pleft:  ldy #$ff
        .byte $2c
pright: ldy #0
        ldx #1
padd:   jsr limit
        bcs play
        cpx #0
        bne :+
        lda #<smile
        ldx #>smile
        bne :++
:       lda #<male
        ldx #>male
:
        jsr push
        ldx #1
        ldy #8
pgo:    stx rpass
        sty tstep
        jsr think
        jsr goals
        jsr sound
        jsr glide_
        inc glides
        jmp play

wait:   clc                     ; A frames from now
        adc frame
:       cmp frame
        bne :-
        rts
        .segment "MORE"
mark:   sta until+1             ; the time until which the face rests: A * 256 frames and some
        lda frame
        clc
        adc #175
        sta until
        lda frame+1
        adc until+1
        sta until+1
        rts
rest:   lda frame+1
        cmp until+1
        bne :+
        lda frame
        cmp until
:       bcc rest
        rts
glide_: lda #$38
        sta cutgoal
        jsr glide
        lda #$14
        sta cutgoal
        rts
hidden: lda #1
        sta hide
        lda #32
        sta tstep
        jsr glide
        lda #0
        sta hide
        ldx #2
        stx rpass
        stx tstep
        rts
        .code
think:  jsr layer1
        jmp layer2
face:   asl                     ; person A of the story
        asl
        asl
        asl
        asl
        tay
        ldx #0
:       lda faces,y
        sta zcur,x
        iny
        inx
        cpx #32
        bne :-
        rts
        .include "think.inc"
        .include "glide.inc"
        .include "text.inc"
        .include "music.inc"
        .include "gen_text.inc"
        .include "play.inc"
        .include "init.inc"
