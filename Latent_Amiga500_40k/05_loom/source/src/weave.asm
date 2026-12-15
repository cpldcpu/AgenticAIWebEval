; LOOM. Two 8.8 phase accumulators traverse independent shuttle paths.
; Each path entry holds a coarse row/column displacement and a fine delay.
; All four low pointers are written before the first fetch of each scanline.
    xdef weave
    section .text,code
weave:
    movem.l d2-d7/a2-a6,-(sp)
    move.l 48(sp),a0
    move.l 52(sp),a1
    move.l 56(sp),a2
    move.l 60(sp),a3
    movem.w (a3),d0-d3/a4-a5
    move.l 16(a3),a6
    move.w #223,d7
.line:
    move.w d0,d4
    lsr.w #6,d4
    and.w #1020,d4
    move.l (a1,d4.w),d4
    move.w d1,d5
    lsr.w #6,d5
    and.w #1020,d5
    move.l (a2,d5.w),d5
    move.w d5,d6
    lsl.w #4,d6
    or.w d4,d6
    move.w d6,18(a0)
    swap d4
    swap d5
    add.w a4,d4
    add.w a5,d5
    and.w #$3fff,d4
    and.w #$3fff,d5
    or.w 12(a3),d4
    or.w 14(a3),d5
    ; Match the odd-plane word offset and wrap at material row 64.
    ; A6 contains the register and the base address low word.
    move.w d4,d6
    and.l #$1f9e,d6
    add.l a6,d6
    move.l d6,20(a0)
    move.w d4,2(a0)
    move.w d5,6(a0)
    add.w #64,d4
    add.w #64,d5
    move.w d4,10(a0)
    move.w d5,14(a0)
    add.w d2,d0
    add.w d3,d1
    lea 28(a0),a0
    cmp.w #28,d7
    bne.s .nowrap
    addq.l #4,a0
.nowrap:
    dbra d7,.line
    movem.l (sp)+,d2-d7/a2-a6
    rts

    ; The wheel bed uses a simple vertical wrap on the same copper template.
    ; One row lookup is enough for the fixed shafts and the moving belt.
    xdef mill
mill:
    movem.l d2-d5,-(sp)
    move.l 20(sp),a0
    move.w 26(sp),d0
    move.w #$880a,d1
    move.w #223,d2
.row:
    and.w #$3fff,d0
    move.w d0,d3
    or.w #$400a,d3
    move.w d1,2(a0)
    move.w d3,6(a0)
    add.w #64,d1
    add.w #64,d3
    move.w d1,10(a0)
    move.w d3,14(a0)
    move.w #$88,18(a0)
    move.w #$1fe,20(a0)
    add.w #64,d1
    and.w #$bfff,d1
    add.w #128,d0
    lea 28(a0),a0
    cmp.w #28,d2
    bne.s .stay
    addq.l #4,a0
.stay:
    dbra d2,.row
    movem.l (sp)+,d2-d5
    rts
