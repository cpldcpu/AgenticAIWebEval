 ; Four 4-bit pixels become four 16-bit plane words.
 ; a0 = span stream, a1/a2 = high/low replicated nibbles, a3 = 8-byte groups
        xdef    map_spans
        section .text,code
map_spans:
        movem.l a2-a5,-(sp)
        move.l  20(sp),a0
        move.l  24(sp),a1
        move.l  28(sp),a2
        move.l  32(sp),a3
        lea     .finish(pc),a5
        ; Only groups leaving the silhouette must be erased. All groups
        ; inside the new spans are overwritten, including transparent texels.
        moveq   #0,d0
.erase:
        move.w  (a0)+,d1
        bmi.s   .next
        lea     (a3,d1.w),a4
        move.l  d0,(a4)+
        move.l  d0,(a4)
        bra.s   .erase
.next:
        move.w  (a0)+,d0
        bmi.w   .done
        lea     (a3,d0.w),a4
        move.w  (a0)+,d1
        lsl.w   #3,d1
        adda.w  d1,a4
        ; Each unrolled block is 32 bytes. Enter at the last N blocks.
        lsl.w   #2,d1
        neg.w   d1
        jmp     (a5,d1.w)
disp    set     -160
        rept    20
        move.w  (a0)+,d1
        move.l  (a1,d1.w),d0
        move.w  (a0)+,d1
        or.l    (a2,d1.w),d0
        movep.l d0,disp(a4)
        move.w  (a0)+,d1
        move.l  (a1,d1.w),d0
        move.w  (a0)+,d1
        or.l    (a2,d1.w),d0
        movep.l d0,disp+1(a4)
disp    set     disp+8
        endr
.finish:
        bra.w   .next
.done:
        movem.l (sp)+,a2-a5
        rts
