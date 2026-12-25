; The player: three streams of notes, wave tables, pulse and vibrato, one filter. One call per frame, 5 frames per row. From Between Us (C64 one-file 01), with patterns,
; a song position and a filter that can change its voices.
; Stream: $00-$5F note | $60 rest | $61 note without a new attack, then the note | $80+n: length n rows | $C0+n: instrument n
;         $E0 cutoff, target, step | $E1 pattern (address) | $E2 end of a pattern | $E3 value for $D417 | $E4 jump (address) | $FF end (stay silent)
        .export musicinit, musicplay, row, tick, vols
        .exportzp mptr
ROW     = 5
        .zeropage
mptr:   .res 2
sidx:   .res 1
flo:    .res 1
fhi:    .res 1
        .segment "RES"
musicinit:
        ldx #24
        lda #0
:       sta $d400,x
        dex
        bpl :-
        ldx #2
:       lda strlo,x
        sta plo,x
        lda strhi,x
        sta phi,x
        lda #1
        sta left,x
        lda #0
        sta gate,x
        sta wpos,x
        sta wavev,x
        dex
        bpl :-
        lda #ROW-1
        sta tick
        lda #$1f                ; low pass, full volume
        sta vols
        sta $d418
        lda #$ff
        sta row
        sta row+1
        lda #$f2                ; the filter works on voice 2
        sta $d417
        lda #$40
        sta cut
        sta cutgoal
        rts

musicplay:
        inc tick
        lda tick
        cmp #ROW
        bne :+
        lda #0
        sta tick
        inc row
        bne :+
        inc row+1
:       ldx #2
vloop:  ldy sidoff,x
        sty sidx
        lda tick
        bne norow
        dec left,x
        bne run
        jsr newnote
        jmp vnext
norow:  cmp #ROW-2              ; two frames before the next note: gate off and envelope to zero
        bcc run
        lda left,x
        cmp #1
        bne run
        lda plo,x
        sta mptr
        lda phi,x
        sta mptr+1
        ldy #0
        lda (mptr),y
        cmp #$61
        beq run
        ldy sidx
        lda #0
        sta $d405,y
        sta $d406,y
        lda wavev,x
        and #$fe
        sta $d404,y
        jmp vnext
run:    jsr effects
vnext:  dex
        bpl vloop
        lda cut                 ; the filter walks to its goal
        cmp cutgoal
        beq cutok
        bcc cutup
        sec
        sbc cutstep
        bcc cutset
        cmp cutgoal
        bcs cutsto
cutset: lda cutgoal
        jmp cutsto
cutup:  adc cutstep
        bcs cutset
        cmp cutgoal
        bcs cutset
cutsto: sta cut
cutok:  lda vols
        sta $d418
        lda cut
        sta $d416
        rts

newnote:lda plo,x
        sta mptr
        lda phi,x
        sta mptr+1
        ldy #0
nnext:  lda (mptr),y
        iny
        cmp #$60
        bcs :+
        jmp nnote
:       bne :+
        jmp nrest
:       cmp #$61
        bne :+
        jmp ntie
:
        cmp #$c0
        bcc nlen
        cmp #$e0
        bcc nins
        beq ncut
        cmp #$e2
        bcc npat
        beq nret
        cmp #$e4
        bcc nfil
        beq njmp
        dey                     ; end: stay here
        lda #255
        sta left,x
        sta len,x
        bne nrest1
nlen:   and #$3f
        sta len,x
        jmp nnext
nins:   and #$1f
        sta ins,x
        jmp nnext
npat:   tya                     ; a pattern: remember where it was called from
        clc
        adc #2
        clc
        adc mptr
        sta rlo,x
        lda mptr+1
        adc #0
        sta rhi,x
njmp:   lda (mptr),y
        pha
        iny
        lda (mptr),y
        sta mptr+1
        pla
        sta mptr
        ldy #0
        jmp nnext
nret:   lda rlo,x
        sta mptr
        lda rhi,x
        sta mptr+1
        ldy #0
        jmp nnext
nfil:   lda (mptr),y
        sta $d417
        iny
        jmp nnext
ncut:   lda (mptr),y
        sta cutgoal
        iny
        lda (mptr),y
        sta cutstep
        iny
        jmp nnext
nrest1:
nrest:  lda len,x
        sta left,x
        jsr nsave
        lda #0
        sta gate,x
        ldy sidx
        lda wavev,x
        and #$fe
        sta wavev,x
        sta $d404,y
        rts
ntie:   lda (mptr),y
        iny
        sta note,x
        lda len,x
        sta left,x
        jsr nsave
        jmp effects
nnote:  sta note,x
        lda len,x
        sta left,x
        jsr nsave
        ldy ins,x
        lda iwave,y
        sta wpos,x
        lda ipul,y
        sta pul,x
        lda ivdel,y
        sta vdel,x
        lda #1
        sta gate,x
        lda #0
        sta vph,x
        lda iad,y
        pha
        lda isr,y
        ldy sidx
        sta $d406,y
        pla
        sta $d405,y
        jmp effects
nsave:  tya
        clc
        adc mptr
        sta plo,x
        lda mptr+1
        adc #0
        sta phi,x
        rts

effects:lda gate,x
        bne :+
        rts
:       ldy wpos,x              ; wave table: wave form and note
        lda wtwave,y
        cmp #$ff
        bne :+
        lda wtnote,y
        sta wpos,x
        tay
        lda wtwave,y
:       sta wavev,x
        lda wtnote,y
        inc wpos,x
        cmp #$80
        bcs absn
        clc
        adc note,x
        bcc rel
absn:   and #$7f
        tay
        lda freqlo,y
        sta flo
        lda freqhi,y
        sta fhi
        jmp fout
rel:    tay
        lda freqlo,y
        sta flo
        lda freqhi,y
        sta fhi
        lda vdel,x              ; vibrato after a delay: a triangle, scaled with the pitch
        beq vib
        dec vdel,x
        jmp fout
vib:    sty mptr
        ldy ins,x
        lda ivib,y
        beq fout
        sta mptr+1               ; shift
        ldy mptr
        lda freqlo+1,y
        sec
        sbc freqlo,y
        sta mptr
        lda freqhi+1,y
        sbc freqhi,y
        ldy mptr+1
:       lsr
        ror mptr
        dey
        bne :-
        inc vph,x
        lda vph,x
        and #7
        tay
        lda vibtab,y            ; -2..2 times the step
        beq fout
        bmi vneg
        tay
:       lda flo
        clc
        adc mptr
        sta flo
        bcc :+
        inc fhi
:       dey
        bne :--
        beq fout
vneg:   and #$7f
        tay
:       lda flo
        sec
        sbc mptr
        sta flo
        bcs :+
        dec fhi
:       dey
        bne :--
fout:   ldy sidx
        lda flo
        sta $d400,y
        lda fhi
        sta $d401,y
        lda pul,x               ; pulse width: the upper 8 bits of 12, moving up and down between $18 and $e8
        sta mptr
        asl
        asl
        asl
        asl
        sta $d402,y
        lda mptr
        lsr
        lsr
        lsr
        lsr
        sta $d403,y
        ldy ins,x
        lda pdir,x
        bne :+
        lda mptr
        clc
        adc ipspd,y
        sta pul,x
        cmp #$e8
        bcc :++
        lda #1
        sta pdir,x
        bne :++
:       lda mptr
        sec
        sbc ipspd,y
        sta pul,x
        cmp #$18
        bcs :+
        lda #0
        sta pdir,x
:       ldy sidx
        lda wavev,x
        sta $d404,y
        rts

tick:   .byte 0
row:    .word 0                 ; rows since the start
vols:   .byte 0
rlo:    .res 3
rhi:    .res 3
cut:    .byte 0
cutgoal:.byte 0
cutstep:.byte 1
plo:    .res 3
phi:    .res 3
left:   .res 3
len:    .res 3
ins:    .res 3
note:   .res 3
gate:   .res 3
wpos:   .res 3
wavev:  .res 3
pul:    .res 3
vdel:   .res 3
vph:    .res 3
pdir:   .res 3
sidoff: .byte 0, 7, 14
vibtab: .byte 0, 1, 2, 1, 0, $81, $82, $81
        .include "song.inc"
