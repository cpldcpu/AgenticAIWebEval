        xdef    road_lines
        section .text,code
; Each scanline steers by a signed Q8 increment. Fine scroll handles the
; low nibble, and a change of coarse word adds +/- 2 to both modulos.
road_lines:
        movem.l d2-d7,-(sp)
        move.l  28(sp),a0
        move.w  34(sp),d2
        move.w  #$4000,d3
        move.l  #$9f07fffe,d5
        move.l  #$01000000,d6
        move.w  #140,d7
.line:
        move.l  d5,(a0)+
        move.w  d3,d0
        lsr.w   #8,d0
        not.w   d0
        and.w   #15,d0
        move.w  d0,d1
        lsl.w   #4,d0
        or.w    d1,d0
        move.w  #$102,(a0)+
        move.w  d0,(a0)+
        move.w  d3,d0
        add.w   d2,d3
        move.w  d3,d1
        and.w   #$f000,d1
        and.w   #$f000,d0
        sub.w   d0,d1
        rol.w   #5,d1
        and.w   #30,d1
        cmp.w   #30,d1
        bne.s   .forward
        moveq   #-2,d1
.forward:
        add.w   #18,d1
        move.w  #$108,(a0)+
        move.w  d1,(a0)+
        move.w  #$10a,(a0)+
        move.w  d1,(a0)+
        add.l   d6,d5
        bcc.s   .next
        move.l  #$ffdffffe,(a0)+
.next:  dbra    d7,.line
        movem.l (sp)+,d2-d7
        rts
