; The depacker for tools/pack.mjs. Include it and call "depack" with src and dst set and bits = $80.
; It is also meant for parts unpacked during a show. Clobbers A, X, Y. At the end dst points behind the output.
; Zero page, supplied by the caller: src (2), dst (2), mptr (2), cnt (2), off (2), bits (1)
; Define DEPACK_FLASH to show stripes in the border while it works ($01 must be $34 then).
.macro getbit
        .local ok
        asl bits
        bne ok
        jsr refill
ok:
.endmacro

; Write a byte, count down; Z is set after the last one. Inline, because it runs for every byte.
.macro store LOOP
        .local a1, a2
        sta (dst),y
        inc dst
        bne a1
        inc dst+1
a1:     lda cnt
        bne a2
        dec cnt+1
a2:     dec cnt
        bne LOOP
        lda cnt+1
.endmacro

depack: ldy #0
literals:
        jsr gamma
lcopy:  lda (src),y
        inc src
        bne :+
        inc src+1
:       store lcopy
        bne lcopy
        getbit
        bcs newoff
        jsr gamma               ; the last offset again
        jmp mcopy
newoff: jsr gamma
        lda cnt+1
        bne done                ; 256 marks the end
        dec cnt
        lda cnt
        eor #$ff                ; offset - 1 is kept inverted: adding it subtracts the offset
        sta off+1
        lda (src),y
        inc src
        bne :+
        inc src+1
:       eor #$ff
        sta off
        jsr gamma
        inc cnt
        bne mcopy
        inc cnt+1
mcopy:
.ifdef DEPACK_FLASH
        lda cnt
        inc $01                 ; $35: I/O visible
        sta $d020
        dec $01
.endif
        clc
        lda dst
        adc off
        sta mptr
        lda dst+1
        adc off+1
        sta mptr+1
mloop:  lda (mptr),y
        inc mptr
        bne :+
        inc mptr+1
:       store mloop
        bne mloop
        getbit
        bcs newoff
        jmp literals

done:   rts

gamma:  lda #1
        sta cnt
        sty cnt+1
gloop:  getbit
        bcs done
        getbit
        rol cnt
        rol cnt+1
        jmp gloop

refill: lda (src),y             ; carry is 1 here: it becomes the end mark of the new byte
        inc src
        bne :+
        inc src+1
:       rol
        sta bits
        rts
