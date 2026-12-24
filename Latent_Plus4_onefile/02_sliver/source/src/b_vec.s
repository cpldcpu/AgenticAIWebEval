; SLIVER: the solid. Nothing is ever redrawn: between two pictures only the slivers between the old and the new place of every
; edge change, and they are flipped with EOR. An edge flips colour A eor colour B; a hidden face has colour 0.
; Even lines are drawn in one frame, odd lines in the next.
        .include "core.inc"
        .export vecinit, vecstart, vecframe, vdone
        .exportzp obj, c3, c3r

        .zeropage
obj:    .res 2                  ; the part: see art/shapes.py for the layout
kp:     .res 2                  ; key frame
kf:     .res 1                  ; frame in the key, 0-7
kn:     .res 1                  ; keys left
par:    .res 1                  ; field: 0 even, 1 odd lines
nv:     .res 1
ne:     .res 1
e:      .res 1
xf:     .res 1
xi:     .res 1
sl:     .res 1
sh:     .res 1
v:      .res 1
vs:     .res 1                  ; the colour the code is set to
vo:     .res 1
vn:     .res 1
sa:     .res 1
sb:     .res 1
tm:     .res 1
p:      .res 2
en:     .res 1
en1:    .res 1                  ; end in the band
to:     .res 1
bo:     .res 1
tn:     .res 1
bn:     .res 1
rt:     .res 1
rb:     .res 1
k:      .res 1
fc:     .res 1
ma:     .res 1                  ; line in the field 0
chg:    .res 2                  ; faces that change
msk:    .res 2
f1l:    .res 2                  ; pointers for the multiplication
f1h:    .res 2
f2l:    .res 2
f2h:    .res 2
m0:     .res 1
m1:     .res 1
m2:     .res 1
sg:     .res 1
vdone:  .res 1
c3:     .res 1
c3r:    .res 1

vxl     = VS                    ; vertices: position 8.8, step per frame 8.8
vxh     = VS+$10
vyl     = VS+$20
vyh     = VS+$30
dxl     = VS+$40
dxh     = VS+$50
dyl     = VS+$60
dyh     = VS+$70
cyn     = VS+$80                ; first line of this field below the vertex
frc     = VS+$90                ; and how far away it is, in steps of two lines
cyo     = VS+$a0                ; the same line when this field was drawn last; field 0, field 1
omask   = VS+$c0                ; faces then: field 0 low, high, field 1
ve      = VS+$d0                ; what every edge flips; field 0, +$20 field 1
M1      = $0400                 ; per line: one x of a face, or 255
BP      = $3f00                 ; line -> page of the pointers
HT      = $3800                 ; signed n / 32
recip   = $0500                 ; 128-255 -> 32768/n

        .segment "CODE2"
; tables
vecinit:
        ldx #0
        stx p
        stx vs
        stx f1l                 ; squares: f(n) = n*n/4, n = 0-511, by adding up
        stx m0
        stx m1
        stx m2
        lda #>SQ
        sta f1l+1
        lda #>(SQ+$200)
        sta f1h+1
        stx f1h
        ldx #0                  ; n low
        ldy #0
@sq:    lda m1                  ; m2:m1:m0 = n*n/4 * 256 .. kept as 16.8 (quarters)
        sta (f1l),y
        lda m2
        sta (f1h),y
        ; (n+1)^2/4 - n^2/4 = (2n+1)/4 = n/2 + 1/4
        lda f1l+1
        and #1                  ; n high
        lsr
        tya
        ror
        sta tm                  ; n/2, carry: half
        lda #$40
        bcc :+
        lda #$c0
:       clc
        adc m0
        sta m0
        lda m1
        adc tm
        sta m1
        bcc :+
        inc m2
:       iny
        bne @sq
        inc f1l+1
        inc f1h+1
        lda f1h+1
        cmp #>(SQ+$400)
        bne @sq
        ldx #0                  ; g(n) = f(|n - 255|)
@g:     txa
        eor #$ff
        tay
        lda SQ,y                ; n = 0-255: 255 - n
        sta SQ+$400,x
        lda SQ+$200,y
        sta SQ+$600,x
        lda SQ+1,x              ; n = 256-511: n - 255
        sta SQ+$500,x
        lda SQ+$201,x
        sta SQ+$700,x
        inx
        bne @g
        ldx #0                  ; column pointers and masks
@pt:    txa
        and #$0c
        asl
        asl
        asl
        asl
        sta PT,x
        txa
        lsr
        lsr
        lsr
        lsr
        clc
        adc #>CH
        sta PT+128,x
        lda PT,x
        clc
        adc #<($800-64)
        sta PT+$100,x
        lda PT+128,x
        adc #>($800-64)
        sta PT+$180,x
        lda PT+$100,x
        clc
        adc #<($800-64)
        sta PT+$200,x
        lda PT+$180,x
        adc #>($800-64)
        sta PT+$280,x
        txa
        and #3
        tay
        .repeat 3, I
        lda mm,y
        and #(I+1)*$55
        sta MV+$100+I*$100,x
        eor #(I+1)*$55
        sta MV+$180+I*$100,x
        .endrepeat
        inx
        bpl @pt
        ldx #0
:       lda #255
        sta M1,x
        txa                     ; signed / 32
        lsr
        lsr
        lsr
        lsr
        lsr
        cmp #4
        bcc @p
        ora #$f8
@p:     sta HT,x
        txa
        asl
        rol
        rol
        and #3
        ora #>PT
        sta BP,x
        inx
        bne :-
        ldx #128                ; 32768 / n by repeated comparison
        stx m0
@rc:    lda #0                  ; high = 128 = $8000 / $100
        sta m2                  ; quotient bit by bit: remainder in A
        lda #$80
        sta tm
        ldy #16
        stx m1
        lda #0
        sta sa
        sta sb
@dv:    asl sa                  ; dividend $8000
        rol tm
        rol
        bcs @sb
        cmp m1
        bcc :+
@sb:    sbc m1
        inc sa
:       dey
        bne @dv
        lda sa
        ldy tm
        beq :+
        lda #255                ; n = 128: 256
:       sta recip,x
        inx
        bne @rc
        lda #>SQ
        sta f1l+1
        lda #>(SQ+$200)
        sta f1h+1
        lda #>(SQ+$400)
        sta f2l+1
        lda #>(SQ+$600)
        sta f2h+1
        rts
mm:     .byte $ff,$3f,$0f,$03

; a new part: obj points to it; the picture must be empty
vecstart:
        ldy #0
        lda (obj),y
        sta nv
        iny
        lda (obj),y
        sta ne
        iny
        lda (obj),y
        sta kn
        lda obj
        clc
        adc #H_POS
        sta kp
        lda obj+1
        adc #0
        sta kp+1
        ldx #0                  ; first positions: 4 bytes per vertex
        ldy #0
:       lda (kp),y
        sta vxl,x
        iny
        lda (kp),y
        sta vxh,x
        iny
        lda (kp),y
        sta vyl,x
        iny
        lda (kp),y
        sta vyh,x
        iny
        inx
        cpx nv
        bne :-
        tya
        jsr addkp
        ldx #$3f                ; nothing is visible yet
        lda #0
        sta kf
        sta vdone
:       sta ve,x
        dex
        bpl :-
        ldx #3
:       sta omask,x
        dex
        bpl :-
        ; the tables of the part into the code
        lda obj
        clc
        adc #H_EA
        sta c_ea+1
        lda obj+1
        adc #0
        sta c_ea+2
        lda obj
        clc
        adc #H_EB
        sta c_eb+1
        lda obj+1
        adc #0
        sta c_eb+2
        lda obj
        clc
        adc #H_F1
        sta c_f1+1
        lda obj+1
        adc #0
        sta c_f1+2
        lda obj
        clc
        adc #H_F2
        sta c_f2+1
        lda obj+1
        adc #0
        sta c_f2+2
        lda obj
        clc
        adc #H_FCOL
        sta c_fc+1
        lda obj+1
        adc #0
        sta c_fc+2
        lda obj
        clc
        adc #H_FS
        sta c_fs+1
        lda obj+1
        adc #0
        sta c_fs+2
        lda obj
        clc
        adc #H_FL
        sta c_fl+1
        lda obj+1
        adc #0
        sta c_fl+2
        rts
addkp:  clc
        adc kp
        sta kp
        bcc :+
        inc kp+1
:       rts

; one frame
vecframe:
        lda c3r                 ; the third one sits in 640 cells: five rows per frame
        cmp #20
        bcs :+
        jsr cells
:       lda vdone
        beq :+
        rts
:       lda kf
        bne @move
        lda kn                  ; next key: steps of all vertices
        bne :+
        inc vdone
        rts
:       dec kn
        ldx #0
        ldy #0
:       lda (kp),y              ; 1/32 pixel per frame, signed
        sta tm
        asl
        asl
        asl
        sta dxl,x
        sty m0
        ldy tm
        lda HT,y
        sta dxh,x
        ldy m0
        iny
        lda (kp),y
        sta tm
        asl
        asl
        asl
        sta dyl,x
        sty m0
        ldy tm
        lda HT,y
        sta dyh,x
        ldy m0
        iny
        inx
        cpx nv
        bne :-
        tya
        jsr addkp
        ldy #16                 ; the three colours of this key
        lda (kp),y
        sta $ff16
        iny
        lda (kp),y
        sta $ff17
        iny
        lda (kp),y
        cmp c3
        beq @move
        sta c3
        lda #0
        sta c3r
@move:  lda par
        eor #1
        sta par
        eor #1
        sta ma                  ; 1 for the even field: see below
        ldx nv
        dex
@v:
        lda vxl,x
        clc
        adc dxl,x
        sta vxl,x
        lda vxh,x
        adc dxh,x
        sta vxh,x
        lda vyl,x
        clc
        adc dyl,x
        sta vyl,x
        lda vyh,x
        adc dyh,x
        sta vyh,x
        lda vyl,x               ; first line of the field at or below y: (y + 1.5 - field) / 2
        clc
        adc #$7f
        sta m0
        lda vyh,x
        adc ma
        lsr
        ror m0
        asl
        ora par
        sta cyn,x
        lda m0
        eor #$ff
        sta frc,x
        dex
        bpl @v
        ; which faces are to be seen?
        ldx par
        beq :+
        ldx #2
:       ldy kf
        lda (kp),y
        sta msk
        eor omask,x
        sta chg
        lda msk
        sta omask,x
        tya
        clc
        adc #8
        tay
        lda (kp),y
        sta msk+1
        eor omask+1,x
        sta chg+1
        lda msk+1
        sta omask+1,x
        ldx ne
        dex
        stx e
edge:   ldx e
        lda par
        beq :+
        txa
        ora #$20
        tax
:       lda ve,x
        sta vo
        sta vn
        lda chg
        ora chg+1
        beq :+
        jsr newve
:       lda vo
        ora vn
        bne :+
        jmp enext
:       lda e
        tax
        ora #>EDGES
        sta ml_c+2
        sta ch_o+2
        sta ch_s+2
        sta pl_s+2
        sta g_o+2
        sta g_s+2
c_ea:   lda $ffff,x
        sta tm
c_eb:   ldy $ffff,x
        ldx tm
        lda cyn,x               ; X: the upper end of the new picture, Y: the lower
        cmp cyn,y
        bcc :+
        stx tm
        tya
        tax
        ldy tm
:       lda cyn,x
        sta tn
        lda cyn,y
        sta bn
        lda vxh,x
        sta rt
        lda vxh,y
        sta rb
        lda par
        bne @odd
        lda cyo,x
        sta to
        lda cyo,y
        sta bo
        jmp @both
@odd:   lda cyo+$10,x
        sta to
        lda cyo+$10,y
        sta bo
@both:  lda tn
        cmp bn
        beq :+
        jsr slope
:       lda vo
        bne :+
        jmp plain
:       jsr setv
        lda to
        cmp bo
        bcs :+
        cmp bn
        bcs :+
        lda tn
        cmp bo
        bcs :+
        cmp bn
        bcs :+
        jmp fast
:       jmp slow

; colours on both sides of edge e, from msk; X: index in ve
newve:  stx k
        ldx e
c_f1:   lda $ffff,x
        jsr fcolour
        sta vn
        ldx e
c_f2:   lda $ffff,x
        jsr fcolour
        eor vn
        sta vn
        ldx k
        sta ve,x
        rts
fcolour: tax                    ; face A, 255: none
        bmi fc_0
        cmp #8
        bcs fc_h
        lda msk
        and bits,x
        beq fc_0
        bne c_fc
fc_h:   lda msk+1
        and bits-8,x
        beq fc_0
c_fc:   lda $ffff,x
        rts
fc_0:   lda #0
        rts
bits:   .byte 1,2,4,8,16,32,64,128

; the edge from vertex X down to vertex Y: slope per two lines, and x on the first line
slope:  lda vxl,x
        sta xf
        lda vxh,x
        sta xi
        lda frc,x
        sta tm
        lda vyl,y               ; height m2:k, 1/256 lines
        sec
        sbc vyl,x
        sta k
        lda vyh,y
        sbc vyh,x
        sta m2
        lda vxl,y               ; dx: sign and size m1:m0
        sec
        sbc vxl,x
        sta m0
        lda vxh,y
        sbc vxh,x
        ror sg                  ; bit 7 set: to the right
        bit sg
        bmi :+
        eor #$ff
        tay
        lda m0
        eor #$ff
        clc
        adc #1
        sta m0
        tya
        adc #0
:       sta m1
        ldx #0                  ; height, shifted up by X, to 128-255
        lda m2
        bmi @nd
        ora k
        bne :+
        inc k
:       lda m2
@nm:    asl k
        rol
        inx
        cmp #128
        bcc @nm
@nd:    tay
        asl k                   ; rounded
        bcc :+
        iny
        bne :+
        dey
:       lda recip,y
        sta f1l
        sta f1h
        eor #$ff
        sta f2l
        sta f2h
        lda bn                  ; only one line: x directly
        sec
        sbc tn
        cmp #2
        bne :+
        jmp one
:       sec                     ; dx * R = m1:m0:sa
        ldy m0
        lda (f1l),y
        sbc (f2l),y
        sta sa
        lda (f1h),y
        sbc (f2h),y
        sta m0
        sec
        ldy m1
        lda (f1l),y
        sbc (f2l),y
        sta sb
        lda (f1h),y
        sbc (f2h),y
        sta m1
        lda sb
        clc
        adc m0
        sta m0
        bcc :+
        inc m1
:       cpx #2                  ; slope 8.8 = the product >> (14 - X)
        bcs @r
        lda #0                  ; X = 0, 1: up by 2 or 3, and a byte further
        asl sa
        rol m0
        rol m1
        rol
        asl sa
        rol m0
        rol m1
        rol
        dex
        bmi :+
        asl sa
        rol m0
        rol m1
        rol
:       ldx m1
        stx m0
        sta m1
        jmp @ok
@r:     cpx #6                  ; else >> 8 is done, 6 - X to go
        beq @ok
        bcs @up
        lda m0
@dn:    lsr m1
        ror
        inx
        cpx #6
        bne @dn
        sta m0
        beq @ok
        bne @ok
@up:    asl sa
        rol m0
        rol m1
        dex
        cpx #6
        bne @up
@ok:    lda tm                  ; x on the first line: + slope * fraction
        jsr part
        bit sg
        bpl @left
        lda m0
        sta sl
        lda m1
        sta sh
        rts
@left:  lda #0
        sec
        sbc m0
        sta sl
        lda #0
        sbc m1
        sta sh
        rts
; x = x + dx * share, share = 2 * fraction / height
one:    ldy tm
        sec
        lda (f1l),y
        sbc (f2l),y
        sta sa
        lda (f1h),y
        sbc (f2h),y
        sta sb
        inx
        inx
        lda #0
:       asl sa
        rol sb
        rol
        dex
        bne :-
        ldx #0
        stx sl
        stx sh
; x = x +- m1:m0 * A / 256
part:   sta f1l
        sta f1h
        eor #$ff
        sta f2l
        sta f2h
        sec
        ldy m0
        lda (f1l),y
        sbc (f2l),y
        lda (f1h),y
        sbc (f2h),y
        sta sa
        ldy m1
        bne :+
        sty sb
        beq @a
:       sec
        lda (f1l),y
        sbc (f2l),y
        tax
        lda (f1h),y
        sbc (f2h),y
        sta sb
        txa
        clc
        adc sa
        sta sa
        bcc @a
        inc sb
@a:     bit sg
        bpl :+
        lda xf
        clc
        adc sa
        sta xf
        lda xi
        adc sb
        sta xi
        rts
:       lda xf
        sec
        sbc sa
        sta xf
        lda xi
        sbc sb
        sta xi
        rts

; the edge was not visible: only its places
plain:  ldx tn
        jmp pl_t
pl_l:   lda xi
pl_s:   sta EDGES,x
        lda xf
        clc
        adc sl
        sta xf
        lda xi
        adc sh
        sta xi
        inx
        inx
pl_t:   cpx bn
        bcc pl_l
        jmp enext
; the usual case: upper end above lower end, before and now, and common lines
fast:   ldx tn
        cpx to
        beq mid
        bcs @old
:       jsr newline             ; new lines at the top
        lda rt
        jsr span
        inx
        inx
        cpx to
        bne :-
        beq mid
@old:   ldx to
:       jsr oldline
        lda rt
        jsr span
        inx
        inx
        cpx tn
        bne :-
mid:    lda bo
        cmp bn
        bcc :+
        lda bn
:       sta en
        cpx en
        bne :+
        jmp mend
:
        lda sl
        sta l_sl+1
        lda sh
        sta l_sh+1
        txa
        tay
band:   tya                     ; line -> band, and the line where it ends
        and #$c0
        clc
        adc #64
        cmp en
        bcc :+
        lda en
:       sta en1
        lda BP,y
        sta c_1+2
        sta c_2+2
        sta c_3+2
        sta c_4+2
        sta c_5+2
        sta c_6+2
        sta c_7+2
        sta c_8+2
        sta c_9+2
        sta c_10+2
        ldx xf
        lda xi
        jmp ml_c
ml:     txa
l_sl:   adc #0
        tax
        lda xi
l_sh:   adc #0
        sta xi
ml_c:   cmp EDGES,y
        bne ch
mn:     iny
        iny
        cpy en1
        bcc ml
mb:     clc                     ; one step more, and on to the next band
        txa
        adc sl
        sta xf
        lda xi
        adc sh
        sta xi
        cpy en
        bne band
        tya
        tax
mend:   cpx bn
        beq @o
:       jsr newline             ; new lines at the bottom
        lda rb
        jsr span
        inx
        inx
        cpx bn
        bne :-
        jmp enext
@o:     cpx bo
        beq @e
:       jsr oldline
        lda rb
        jsr span
        inx
        inx
        cpx bo
        bne :-
@e:     jmp enext

.macro NEXT                     ; next line of the edge
        ldx xf
        iny
        iny
        cpy en1
        bcs :+
        jmp ml
:       jmp mb
.endmacro
ch:     stx xf
ch_o:   ldx EDGES,y             ; X: before, A and xi: now
ch_s:   sta EDGES,y
        txa
        eor xi
        and #$fc
        bne two
c_1:    lda PT,x                ; both in one byte
        sta p
c_2:    lda PT+128,x
        sta p+1
c_a:    lda MV,x
        ldx xi
c_b:    eor MV,x
        eor (p),y
        sta (p),y
        NEXT
two:    cpx xi                  ; neighbours?
        bcs left
        txa                     ; it has moved to the right
        adc #4
        eor xi
        and #$fc
        beq :+
        jmp far
:
c_3:    lda PT,x
        sta p
c_4:    lda PT+128,x
        sta p+1
c_c:    lda MV,x
        eor (p),y
        sta (p),y
        ldx xi
c_5:    lda PT,x
        sta p
c_6:    lda PT+128,x
        sta p+1
c_d:    lda MV+128,x
        eor (p),y
        sta (p),y
        NEXT
left:   txa                     ; to the left
        sbc #4
        eor xi
        and #$fc
        bne far
c_7:    lda PT,x
        sta p
c_8:    lda PT+128,x
        sta p+1
c_e:    lda MV+128,x
        eor (p),y
        sta (p),y
        ldx xi
c_9:    lda PT,x
        sta p
c_10:   lda PT+128,x
        sta p+1
c_f:    lda MV,x
        eor (p),y
        sta (p),y
        NEXT
far:    stx sa
        tya
        tax
        lda xi
        jsr span
        txa
        tay
        NEXT

newline: lda xi                 ; next place -> sa, kept
g_s:    sta EDGES,x
        sta sa
        lda xf
        clc
        adc sl
        sta xf
        lda xi
        adc sh
        sta xi
        rts
oldline:
g_o:    lda EDGES,x
        sta sa
        rts

; every other case, line by line: old and new place, and the ends that have passed the line, in pairs
slow:   lda to
        cmp bo
        bcc :+
        lda bo
:       cmp tn
        bcc :+
        lda tn
:       tax
        lda to
        cmp bo
        bcs :+
        lda bo
:       cmp bn
        bcs :+
        lda bn
:       sta en
        jmp @t
@l:     lda #0
        sta k                   ; points so far, mod 2
        cpx to
        rol
        sta tm                  ; upper end above the line, before
        lda #0
        cpx bo
        rol
        sta fc                  ; lower end above the line, before
        cmp tm
        beq :+
        jsr oldline
        inc k
:       lda #0
        cpx tn
        rol
        eor tm
        beq :+
        lda rt
        jsr point
:       lda #0
        cpx bn
        rol
        eor fc
        beq :+
        lda rb
        jsr point
:       cpx tn
        bcc @n
        cpx bn
        bcs @n
        lda xi
        jsr point
        lda sa
        pha
        jsr newline
        pla
        sta sa
@n:     inx
        inx
@t:     cpx en
        bcc @l
        jmp enext
point:  ldy k
        bne :+
        sta sa
        inc k
        rts
:       dec k
        jmp span

enext:  dec e
        bmi :+
        jmp edge
:       ldx nv                  ; the lines of the vertices, for the next time
        dex
        lda par
        bne @o1
:       lda cyn,x
        sta cyo,x
        dex
        bpl :-
        bmi @fl
@o1:    lda cyn,x
        sta cyo+$10,x
        dex
        bpl @o1
@fl:    lda chg                 ; faces that have turned to us or away: a thin polygon
        ora chg+1
        beq @done
        ldx #0
@f:     lsr chg+1
        ror chg
        bcc @n
        stx fc
        jsr face
        ldx fc
@n:     inx
        lda chg
        ora chg+1
        bne @f
@done:  inc kf
        lda kf
        cmp #8
        bne :+
        lda #0
        sta kf
        lda #19
        jmp addkp
:       rts

cells:  tax
        lda ctl,x
        sta p
        lda cth,x
        sta p+1
        ldx #5
@r:     lda c3
        ldy #31
:       sta (p),y
        dey
        sta (p),y
        dey
        sta (p),y
        dey
        sta (p),y
        dey
        bpl :-
        lda p
        clc
        adc #40
        sta p
        bcc :+
        inc p+1
:       inc c3r
        dex
        bne @r
        rts
ctl:    .repeat 20,I
        .byte <(COLOUR+I*40+4)
        .endrepeat
cth:    .repeat 20,I
        .byte >(COLOUR+I*40+4)
        .endrepeat

; flips face X; the lines of its edges come in pairs
face:   stx tm
        lda c_fc+1
        sta @c+1
        lda c_fc+2
        sta @c+2
@c:     lda $ffff,x
        jsr setv
c_fs:   ldy $ffff,x
fa_g:   sty k
c_fl:   lda $ffff,y
        pha
        and #$7f
        jsr faceedge
        ldy k
        iny
        pla
        bpl fa_g
        rts
faceedge: tay
        ora #>EDGES
        sta @a+2
        lda c_ea+1
        sta @ea+1
        lda c_ea+2
        sta @ea+2
        lda c_eb+1
        sta @eb+1
        lda c_eb+2
        sta @eb+2
@ea:    ldx $ffff,y
        lda cyn,x
        sta tn
@eb:    ldx $ffff,y
        lda cyn,x
        cmp tn
        bcs :+
        ldx tn
        sta tn
        txa
:       sta bn
        ldx tn
        jmp @t
@l:
@a:     lda EDGES,x
        ldy M1,x
        cpy #255
        bne :+
        sta M1,x
        jmp @i
:       sty sa
        jsr span
        lda #255
        sta M1,x
@i:     inx
        inx
@t:     cpx bn
        bcc @l
        rts

; flips the pixels between x = sa and x = A on line X by colour v; keeps X
span:   cmp sa
        beq sp_r
        bcs :+
        ldy sa
        sta sa
        tya
:       sta sb
        lda BP,x                ; page of the pointers
        sta sp_p1+2
        sta sp_p2+2
        stx sp_x+1
        ldy sa
sp_p1:    lda PT,y
        sta p
sp_p2:    lda PT+128,y
        sta p+1
        lda sb
        eor sa
        and #$fc
        bne sp_m
s_1:    lda MV,y
        ldy sb
s_2:    eor MV,y
        ldy sp_x+1
        eor (p),y
        sta (p),y
sp_r:   rts
sp_m:
s_3:    lda MV,y
        ldy sp_x+1
        eor (p),y
        sta (p),y
        lda sb
        lsr
        lsr
        sta sp_cn+1
        lda sa
        lsr
        lsr
        sec
sp_cn:    sbc #0                  ; - columns, counts up to 0
        tax
sp_c:     lda p
        clc
        adc #64
        sta p
        bcc :+
        inc p+1
:       inx
        beq sp_last
        lda (p),y
        eor v
        sta (p),y
        jmp sp_c
sp_last:  ldx sb
s_4:    lda MV+128,x
        eor (p),y
        sta (p),y
sp_x:     ldx #0
        rts
; the colour in A: pages of the masks
setv:   sta v
        cmp vs
        beq :+
        sta vs
        and #3
        ora #>MV
        sta s_1+2
        sta s_2+2
        sta s_3+2
        sta s_4+2
        sta c_a+2
        sta c_b+2
        sta c_c+2
        sta c_d+2
        sta c_e+2
        sta c_f+2
:       rts
        .include "../gen/shapes.inc"
