 ; Copper chunky display. Each lookup writes just the value of a MOVE.
        xdef    texdraw
        section .text,code
texdraw:
        move.l  a2,-(sp)
        move.l  8(sp),a0
        move.l  12(sp),a1
        move.l  16(sp),a2
        moveq   #47,d1
.row:
offset  set     0
        rept    38
        move.w  (a0)+,d0
        move.w  (a1,d0.w),offset(a2)
offset  set     offset+4
        endr
        lea     180(a2),a2
        dbra    d1,.row
        move.l  (sp)+,a2
        rts
