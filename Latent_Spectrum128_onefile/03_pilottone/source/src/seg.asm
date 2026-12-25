; A line from B,C to D,E: one dot per column
seg:    ld a,d
        sub b
        ret z
        jr nc,.ok
        ld a,b
        ld b,d
        ld d,a
        ld a,c
        ld c,e
        ld e,a
        ld a,d
        sub b
.ok:    ld ixl,a                ; dots to go
        push bc
        ld l,a
        ld a,e
        sub c
        ld ixh,0
        jr nc,.down
        neg
        inc ixh
.down:  ld b,a                  ; slope = height * 65536 / width / 256
        ld h,INVH
        ld c,(hl)
        dec h
        ld a,(hl)
        ld e,a                  ; the lower part with logarithms: exact enough and much faster
        push de
        call umul
        pop de
        ld d,LOG
        ld a,(de)
        ld e,b
        ex de,hl
        ld h,LOG
        add a,(hl)
        jr nc,.nolow
        ld l,a
        inc h                   ; EXPH
        ld l,(hl)
        ld h,0
        add hl,de
        ex de,hl
.nolow: ex de,hl
        ld a,ixh
        or a
        call nz,neghl
        ld a,l
        ld (.ml1+1),a
        ld (.ml2+1),a
        ld (steep.ml+1),a
        ld a,h
        ld (.mh1+1),a
        ld (.mh2+1),a
        ld (steep.mh+1),a
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,l
        ld (.m8l+1),a
        ld (steep.m8+1),a
        ld a,h
        ld (.m8h+1),a
        pop bc
        ld a,b
        rrca
        rrca
        rrca
        rrca
        and 15
        IF NOTED
        add a,SB >> 8
        ELSE
        add a,CB >> 8
        ENDIF
        ld h,a
        ld a,b
        and 8
        add a,a
        add a,a
        add a,a
        add a,a
        or c
        ld l,a
        IF NOTED
        ld a,b
        rrca
        rrca
        rrca
        and 31
        ld iyl,a
        ld a,(side)
        add a,iyl
        ld iyl,a
        ld iyh,high ranges
        ENDIF
        ld e,128                ; the part of the line number behind the point
        ld a,b
        and 7
        jr z,.full
        ld b,a                  ; up to the next cell
        ld c,128
.rot:   rrc c
        djnz .rot
        ld b,a
        ld a,8
        sub b
        cp ixl
        jr c,.less
        ld a,ixl
.less:  ld b,a
        ld a,ixl
        sub b
        ld ixl,a
        IF NOTED
        ld a,l
        ld (note.old+1),a
        ENDIF
.p1:    ld a,(hl)
        xor c
        ld (hl),a
        rrc c
        ld a,e
.ml1:   add a,0
        ld e,a
        ld a,l
.mh1:   adc a,0
        ld l,a
        djnz .p1
        IF NOTED
        call note
        ENDIF
        ld a,ixl
        or a
        ret z
        ld a,l
        xor 128
        ld l,a
        jp m,.full
        inc h
.full:  ld a,ixl                ; whole cells
        rrca
        rrca
        rrca
        and 31
        jr z,.rest
        ld b,a
.f:
        IF NOTED
        ld a,l
        ld (note.old+1),a
        ENDIF
        ld a,e
.m8l:   add a,0
        ld e,a
        ld a,l
.m8h:   adc a,0
        ld c,a
        sub l
        call fragment
        ld a,c
        xor 128
        ld l,a
        jp m,.same
        inc h
.same:
        IF NOTED
        call note
        ENDIF
        djnz .f
.rest:  ld a,ixl
        and 7
        ret z
        ld b,a
        ld c,128
        IF NOTED
        ld a,l
        ld (note.old+1),a
        ENDIF
.p2:    ld a,(hl)
        xor c
        ld (hl),a
        rrc c
        ld a,e
.ml2:   add a,0
        ld e,a
        ld a,l
.mh2:   adc a,0
        ld l,a
        djnz .p2
        IF NOTED
        call note
        ENDIF
        ret
