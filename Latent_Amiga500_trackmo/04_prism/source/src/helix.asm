        xdef    helix_lines
        section .text,code
; dst, 512 consecutive sine bytes, initial phase, step, first byte offset
helix_lines:
        movem.l d2-d7,-(sp)
        move.l  28(sp),a0
        move.l  32(sp),a1
        move.w  38(sp),d2
        move.w  42(sp),d3
        move.w  46(sp),d4
        move.l  #$3c07fffe,d5
        move.l  #$01000000,d6
        move.w  #223,d7
.line:
        move.b  (a1)+,d0
        ext.w   d0
        add.w   d3,d2
        move.w  d2,d1
        lsr.w   #7,d1
        add.w   d1,d0
        and.w   #511,d0
        mulu    #42,d0
        move.w  d0,d1
        sub.w   d4,d1
        sub.w   #42,d1
        move.w  d0,d4
        move.l  d5,(a0)+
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

