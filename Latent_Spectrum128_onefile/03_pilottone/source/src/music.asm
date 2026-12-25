; The music: three voices of the AY, the same player as in CLASH. Each voice reads patterns (song.inc, written by song/song.py), each note plays the steps
; of an instrument.
; Pattern bytes: $00-$5F note, $60-$7F instrument, $80-$BF length of the following notes in units of 2 frames, $C0 rest, $D0-$DF quieter by 0 to 15,
; $FF next pattern. Order: address of a pattern and semitones, 0 = stay silent.
; Instrument: frames before the vibrato, its depth, then for every frame: volume + 16 * tone + 32 * noise, semitones, noise period. $FF: go back.
V_PTR   EQU 0
V_ORDER EQU 2
V_WAIT  EQU 4                   ; frames until the next note
V_LEN   EQU 5
V_INST  EQU 6
V_STEP  EQU 8
V_NOTE  EQU 10
V_TRANS EQU 11
V_QUIET EQU 12
V_AGE   EQU 13
V_ON    EQU 14
V_SIZE  EQU 15

music_init:
        ld hl,voices
        ld de,voices+1
        ld bc,3*V_SIZE-1
        ld (hl),0
        ldir
        ld hl,order_a
        ld (voices+V_ORDER),hl
        ld hl,order_b
        ld (voices+V_SIZE+V_ORDER),hl
        ld hl,order_c
        ld (voices+2*V_SIZE+V_ORDER),hl
        ld hl,nothing
        ld (voices+V_PTR),hl
        ld (voices+V_SIZE+V_PTR),hl
        ld (voices+2*V_SIZE+V_PTR),hl
        ld a,1
        ld (voices+V_WAIT),a
        ld (voices+V_SIZE+V_WAIT),a
        ld (voices+2*V_SIZE+V_WAIT),a
        ret

; all voices go to bar C
music_seek: push bc
        call music_init
        pop bc
        ld l,c                  ; three bytes per bar
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        ex de,hl
        ld ix,voices
        ld b,3
.v:     ld l,(ix+V_ORDER)
        ld h,(ix+V_ORDER+1)
        add hl,de
        ld (ix+V_ORDER),l
        ld (ix+V_ORDER+1),h
        ld a,V_SIZE
        add a,ixl
        ld ixl,a
        jr nc,.n
        inc ixh
.n:     djnz .v
        ret

music:  push ix
        ld a,$3F                ; the mixer: everything off
        ld (regs+7),a
        ld ix,voices
        ld hl,regs
        ld b,$F6                ; the bits of voice A: tone and noise on
        call voice
        ld ix,voices+V_SIZE
        ld hl,regs+2
        ld b,$ED
        call voice
        ld ix,voices+2*V_SIZE
        ld hl,regs+4
        ld b,$DB
        call voice
        pop ix
        ld hl,regs              ; to the chip, registers 0 to 10
        ld de,$FFBF
        ld c,$FD
        xor a
.out:   ld b,d
        out (c),a
        ld b,e
        inc b
        outi
        inc a
        cp 11
        jr nz,.out
        ret

voice:  ld (.reg+1),hl
        ld a,b
        ld (.mix+1),a
        dec (ix+V_WAIT)
        jp nz,.play
        ld l,(ix+V_PTR)
        ld h,(ix+V_PTR+1)
.read:  ld a,(hl)
        inc hl
        cp $60
        jr c,.note
        cp $80
        jr c,.inst
        cp $C0
        jr c,.len
        jr z,.rest
        inc a
        jr z,.order
        dec a
        and 15
        ld (ix+V_QUIET),a
        jr .read
.inst:  sub $60
        add a,a
        ld e,a
        ld d,0
        push hl
        ld hl,instruments
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld (ix+V_INST),a
        ld (ix+V_INST+1),h
        pop hl
        jr .read
.len:   sub $7F
        add a,a
        ld (ix+V_LEN),a
        jr .read
.order: ld l,(ix+V_ORDER)
        ld h,(ix+V_ORDER+1)
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or a
        jr z,.over
        ld a,(hl)
        ld (ix+V_TRANS),a
        inc hl
        ld (ix+V_ORDER),l
        ld (ix+V_ORDER+1),h
        ex de,hl
        jr .read
.over:  ld (ix+V_ON),0          ; the end of the song
        ld (ix+V_WAIT),0
        ret
.rest:  ld (ix+V_ON),0
        jr .set
.note:  add a,(ix+V_TRANS)
        ld (ix+V_NOTE),a
        ld (ix+V_ON),1
        ld (ix+V_AGE),0
        ld e,(ix+V_INST)
        ld d,(ix+V_INST+1)
        inc de
        inc de
        ld (ix+V_STEP),e
        ld (ix+V_STEP+1),d
.set:   ld a,(ix+V_LEN)
        ld (ix+V_WAIT),a
        ld (ix+V_PTR),l
        ld (ix+V_PTR+1),h
.play:  ld a,(ix+V_ON)
        or a
        jr nz,.sound
        ld b,a
        jp .volume
.sound: ld l,(ix+V_STEP)
        ld h,(ix+V_STEP+1)
.step:  ld a,(hl)
        inc hl
        cp $FF
        jr nz,.this
        ld e,(hl)               ; go back
        ld d,$FF
        add hl,de
        jr .step
.this:  ld b,a                  ; B: volume and mixer
        ld c,(hl)               ; C: semitones
        inc hl
        ld a,(hl)
        inc hl
        ld (ix+V_STEP),l
        ld (ix+V_STEP+1),h
        bit 5,b
        jr z,.tone
        ld (regs+6),a
.tone:  ld a,b
        cpl
        rrca                    ; bit 3: no tone, bit 4: no noise
        ld e,a
        ld a,(.mix+1)
        ld d,a
        ld a,e
        bit 3,a
        ld a,d
        jr z,.t1
        or $C7                  ; tone stays off: only the noise bit may become 0
.t1:    bit 4,e
        jr z,.n1
        or $F8
.n1:    ld hl,regs+7
        and (hl)
        ld (hl),a
        ld a,(ix+V_NOTE)
        add a,c
        add a,a
        ld l,a
        ld h,0
        ld de,periods
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld l,(ix+V_INST)
        ld h,(ix+V_INST+1)
        ld a,(ix+V_AGE)
        inc a
        jr z,.old
        ld (ix+V_AGE),a
.old:   sub (hl)                ; vibrato, when the note is old enough
        jr c,.still
        inc hl
        ld c,(hl)
        and 7
        ld l,a
        ld h,0
        push de
        ld de,wave
        add hl,de
        pop de
        ld a,(hl)
        inc c
.deep:  dec c
        jr z,.still
        ld l,a
        rla
        sbc a,a
        ld h,a
        ld a,l
        add hl,de
        ex de,hl
        jr .deep
.still:
.reg:   ld hl,regs
        ld (hl),e
        inc hl
        ld (hl),d
        ld a,b
        and 15
        sub (ix+V_QUIET)
        jr nc,.loud
        xor a
.loud:  ld b,a
.volume: ld a,(.reg+1)          ; register 8, 9 or 10
        sub low regs
        rrca
        add a,low (regs + 8)
        ld l,a
        ld h,high regs
        ld (hl),b
        ret
.mix:   DB 0,0                  ; .mix+1: the bits of this voice

wave:   DB 0,1,2,1,0,-1,-2,-1
nothing: DB $FF
voices: DS 3 * V_SIZE
        ALIGN 16
regs:   DS 16
        INCLUDE "song.inc"
