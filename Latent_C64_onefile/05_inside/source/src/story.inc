; ---- the walk: a script of steps. One step is two frames long, whatever the pictures need
        .segment "MORE"
storyinit:
        lda #<STORY
        sta sp
        lda #>STORY
        sta sp+1
        lda #0
        sta cmdn
        sta debt
        sta figure
        jmp next                ; the first commands load a scene
advance:lda frame
        tax
        sec
        sbc lastf
        stx lastf
        clc
        adc debt
        cmp #12                 ; after loading: do not catch up
        bcc :+
        lda #2
:       sta debt
adv1:   lda debt
        cmp #2
        bcc :+
        sbc #2
        sta debt
        jsr step
        jmp adv1
:       rts

step:   lda cmdt
        beq byhand1
        cmp #1
        beq ahead1
        cmp #4
        bcs still
        ldx cmdi                ; a corner: 2 right, 3 left
        lsr
        lda CORAC,x
        bcc :+
        eor #$ff
        adc #0
:       sta across
        lda CORAL,x
        sta along
        jsr walk
        ldx cmdi
        lda CORAA,x
        jmp round
ahead1: lda speed               ; straight on
        sta along
        lda #0
        sta across
        jsr walk
        jmp done
byhand1:jmp byhand
still:  cmp #6
        beq done                ; waiting
        ldx cmdi                ; on the spot: 4 right, 5 left
        lda TURNA,x
round:  tay
        lda cmdt
        lsr
        tya
        bcc :+
        eor #$ff
        adc #0
:       jsr turn
done:   inc cmdi
        dec cmdn
        bne :++
        lda cmdt                ; a finished turn looks exactly along the axis again
        cmp #2
        bcc :+
        cmp #6
        bcs :+
        lsr
        lda #1
        bcc *+4
        lda #$ff
        clc
        adc quad
        and #3
        sta quad
        sta pa+1
        lda #0
        sta pa
:       jmp next
:       rts

; the next command; those that take no time are carried out at once
fetch:  ldy #0
        lda (sp),y
        inc sp
        bne :+
        inc sp+1
:       rts
next:   jsr fetch
        cmp #7
        bcs event
        sta cmdt
        ldx #0
        stx cmdi
        cmp #0
        beq :+                  ; the joystick
        ldx #CORN
        cmp #2
        beq :+
        cmp #3
        beq :+
        ldx #TURNN
        cmp #4
        beq :+
        cmp #5
        beq :+
        pha
        jsr fetch               ; 1 straight: steps, speed; 6 wait: steps
        tax
        pla
        cmp #1
        bne :+
        txa
        pha
        jsr fetch
        sta speed
        pla
        tax
:       stx cmdn
        rts
event:  bne :+
        jsr fetch               ; 7 text ($ff: none)
        sta twant
        jmp next
:       cmp #8
        bne :+
        jsr fetch               ; 8 a doorway leads somewhere else
        tax
        jsr fetch
        sta JUMP,x
        jmp next
:       cmp #9
        bne :+
        jsr fetch               ; 9 light: 0 full, 7 dark
        sta dimgoal
        jmp next
:       cmp #10
        bne :+
        jsr fetch               ; 10 scene
        jsr scene
        jmp next
:       cmp #11
        bne :+
        jsr fetch               ; 11 the figure
        sta figure
        jmp next
:       cmp #12
        bne :+
        jsr fetch               ; 12 another part of the music
        sta msec
        jmp next
:       cmp #13
        bne :+
        jsr mstop               ; 13 you stop playing, the echo does not know it yet
        jmp next
:       cmp #14
        bne :+
        jsr fetch               ; 14 pace of the music
        sta mspd
        jmp next
:       jsr fetch               ; 15 loudness
        sta volgoal
        jmp next

; walk by (along, across) in the direction of the heading
walk:   lda quad
        lsr
        bcs :++
        beq :+                  ; 0: x = along, y = across
        jsr minus               ; 2: x = -along, y = -across
:       lda along
        ldx across
        jmp both
:       bne :+
        lda across              ; 1: x = -across, y = along
        eor #$ff
        clc
        adc #1
        ldx along
        jmp both
:       jsr minus               ; 3: x = across, y = -along
        lda across
        eor #$ff
        clc
        adc #1
        ldx along
both:   stx across
        jsr goeast
        lda across
        jmp gosouth
minus:  lda along
        eor #$ff
        clc
        adc #1
        sta along
        lda across
        eor #$ff
        clc
        adc #1
        sta across
        rts

turn:   ldy #0
        cmp #$80
        bcc :+
        dey
:       clc
        adc pa
        sta pa
        tya
        adc pa+1
        and #3
        sta pa+1
        rts
; X position += A (signed), through the doorway if there is one
goeast: jsr xgoal
        lda nx+1
        cmp px+1
        beq xset
        php                     ; carry: east
        lda py+1
        asl
        asl
        asl
        asl
        ora nx+1
        tay
        ldx MAP,y
        bmi :+
nogo:   plp
        jmp xset
:       cpx #$c0                ; $80 is felt heading east, $C0 heading west
        ror
        lsr
        and #$40                ; west doorway
        sta t
        pla
        pha
        and #1                  ; east step
        lsr
        ror
        lsr                     ; $40 when heading east
        eor t
        beq nogo                ; the other direction
        plp
        txa
        and #$7f
        tax
        tya
        clc
        adc JUMP,x
        pha
        and #15
        sta nx+1
        pla
        lsr
        lsr
        lsr
        lsr
        sta py+1
xset:   lda nx
        sta px
        lda nx+1
        sta px+1
        rts
xgoal:  ldy #0
        cmp #$80
        bcc :+
        dey
:       clc
        adc px
        sta nx
        tya
        adc px+1
        sta nx+1
        rts
gosouth:jsr ygoal
yset:   lda nx
        sta py
        lda nx+1
        sta py+1
        rts
ygoal:  ldy #0
        cmp #$80
        bcc :+
        dey
:       clc
        adc py
        sta nx
        tya
        adc py+1
        sta nx+1
        rts
; ---- joystick
byhand: lda $dc00
        eor #$ff
        and #$1f
        beq hret
        sta l
        ldx twant               ; nobody needs to be told any more
        cpx #$ff
        beq :+
        ldx #$ff
        stx twant
:       lsr l                   ; up
        bcc :+
        jsr dirs
        jsr stroll
:       lsr l
        bcc :+
        jsr dirs
        jsr back
:       lsr l
        bcc :+
        lda #256-16
        jsr turn
:       lsr l
        bcc hret
        lda #16
        jmp turn
hret:   rts
dirs:   lda pa+1                ; angle / 4
        lsr
        sta h
        lda pa
        ror
        lsr h
        ror
        tax
        lda SINE+64,x
        sta u
        lda SINE,x
        sta v
        rts
back:   lda #0
        sec
        sbc u
        sta u
        lda #0
        sec
        sbc v
        sta v
stroll: lda u
        ldx #90                 ; keep this distance from the wall
        jsr ahead
        jsr xgoal
        lda py+1
        ldy nx+1
        jsr solid
        bne :+
        lda u
        jsr goeast
:       lda v
        ldx #90
        jsr ahead
        jsr ygoal
        lda nx+1
        ldy px+1
        jsr solid
        bne :+
        lda v
        jsr gosouth
:       rts
ahead:  cmp #0
        beq :+
        bmi :++
        txa
:       rts
:       txa
        eor #$ff
        rts
solid:  asl
        asl
        asl
        asl
        sty h
        ora h
        tax
        lda MAP,x
        beq :+
        bmi :+
        rts
:       lda #0
        rts
