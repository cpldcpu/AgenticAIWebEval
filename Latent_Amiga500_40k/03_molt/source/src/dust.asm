; A pair of phase accumulators sweeps a changing knot of luminous spores.
; void dust(u8 *base, s8 *sine, u32 phases, u32 steps)
    xdef dust
    section .text,code
dust:
    movem.l d2-d7/a2,-(sp)
    move.l 32(sp),a0
    move.l 36(sp),a1
    move.l 40(sp),d0
    move.l d0,d1
    swap d1
    move.l 44(sp),d2
    move.l d2,d3
    swap d3
    move.w #191,d7
.loop:
    moveq #0,d4
    move.b d0,d4
    move.b (a1,d4.w),d4
    ext.w d4
    add.w #168,d4
    move.w d4,d6
    lsr.w #3,d6
    not.b d4
    moveq #0,d5
    move.b d1,d5
    move.b (a1,d5.w),d5
    ext.w d5
    asr.w #1,d5
    add.w #104,d5
    mulu.w #44,d5
    add.w d6,d5
    lea (a0,d5.w),a2
    bset d4,(a2)
    bset d4,44(a2)
    add.w d2,d0
    add.w d3,d1
    dbra d7,.loop
    movem.l (sp)+,d2-d7/a2
    rts

