; Boot the two CODE hunks of the merged Shrinkler executable before DOS starts.
    dc.b "DOS",0
    dc.l 0,880
    movem.l d2-d7/a2-a6,-(sp)
    move.l a1,a5
    move.l #42000,d0
    moveq #2,d1
    jsr -198(a6)
    tst.l d0
    beq fail
    move.l d0,a4
    move.w #2,28(a5)
    move.l #40960,36(a5)
    move.l a4,40(a5)
    move.l #1024,44(a5)
    move.l a5,a1
    jsr -456(a6)
    tst.b d0
    bne fail
    move.w #9,28(a5)
    clr.l 36(a5)
    move.l a5,a1
    jsr -456(a6)
    ; Put a small printer's mark in the unused tail of the disk buffer.
    move.l a4,a2
    add.l #40960,a2
    lea mark(pc),a0
    move.l a2,a1
    move.w #(markend-mark)/2-1,d0
.markloop:
    move.w (a0)+,(a1)+
    dbra d0,.markloop
    lea glyph-mark(a2),a1
    move.l a1,d0
    move.w d0,6(a2)
    swap d0
    move.w d0,2(a2)
    move.l a2,$dff080
    move.w #$8380,$dff096
    move.l 20(a4),d0
    lsl.l #2,d0
    add.l #8192,d0
    move.l #$10000,d1
    jsr -198(a6)
    tst.l d0
    beq fail
    move.l d0,a3
    lea 68(a4),a2
    move.l (a2),d0
    lsl.l #2,d0
    addq.l #8,d0
    move.l d0,-4(a2)
    clr.l (a2)
    move.l #$4e714e71,$d0(a4)
    move.l a2,d0
    lsr.l #2,d0
    move.l d0,(a3)
    lea 36(a4),a0
    lea 4(a3),a1
    moveq #6,d0
copy:
    move.l (a0)+,(a1)+
    dbra d0,copy
    move.l 20(a4),d0
    lsl.l #2,d0
    lea 8188(a3),sp
    add.l d0,sp
    move.l a4,a0
    move.l #$4d4f4c54,d0
    jsr 4(a3)
stop:
    bra.s stop
fail:
    movem.l (sp)+,d2-d7/a2-a6
    moveq #-1,d0
    rts


mark:
    dc.w $e0,0,$e2,0,$100,$1200,$102,0,$108,0
    dc.w $8e,$a481,$90,$b4c1,$92,$38,$94,$d0
    dc.w $180,$102,$182,$fc9,$ffff,$fffe
glyph:
    incbin "mark.bin"
markend:


