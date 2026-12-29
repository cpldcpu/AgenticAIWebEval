| SELVAGE / Latent. Build with tools/build.mjs
.text
start:
    pea run
    move.w #38,-(sp)                  | Supexec
    trap #14
    addq.l #6,sp
    clr.w -(sp)
    trap #1
run:
    movem.l d2-d7/a2-a6,-(sp)
    move.w sr,-(sp)
    move.w #0x2700,sr
    move.l 0x70.w,-(sp)
    move.b 0xfffffa07.w,-(sp)
    move.b 0xfffffa09.w,-(sp)
    clr.b 0xfffffa07.w
    clr.b 0xfffffa09.w
    move.b 0xffff8260.w,-(sp)
    move.b 0xffff820a.w,-(sp)
    lea 0xffff8201.w,a0
    movep.w 0(a0),d0
    move.w d0,-(sp)
    movem.l 0xffff8240.w,d0-d7
    movem.l d0-d7,-(sp)
    clr.b 0xffff8260.w
    move.b #2,0xffff820a.w
    move.l #pages+255,d0
    clr.b d0
    move.l d0,back
    add.l #32000,d0
    move.l d0,front
    move.l #vbl,0x70.w
    move.w #0x2300,sr
wait:
    stop #0x2300
    st busy
    btst #0,0xfffffc00.w
    beq.s play
    cmpi.b #0x39,0xfffffc02.w
    beq exit
play:
    bsr music
    move.l back,a0
    move.l front,back
    move.l a0,front
    move.l a0,d0
    lsr.l #8,d0
    lea 0xffff8201.w,a1
    movep.w d0,0(a1)
    lea 640(a0),a0
    moveq #0,d0
    move.w frame,d0
    divu #640,d0
    move.w d0,d7
    lsl.w #4,d7
    lea cues,a5
    adda.w d7,a5
    swap d0
    move.w d0,d5
    add.w d5,d5
    add.w d0,d5                       | wipe advances three lines per tick
    move.l (a5),a3
    move.w 4(a5),d3
    move.w 6(a5),d4
    move.w 8(a5),d2
    | 6 fractional bits keep the slowly changing shear continuous.
    lsl.w #6,d2
    move.w frame,d1
    muls 10(a5),d1
    lsl.w #6,d1
    move.w frame,d0
    and.w #511,d0
    add.w d0,d0
    lea tension,a6
    add.w (a6,d0.w),d2
    lea waves,a1
    lea 2432(a1),a2
    move.w frame,d0
    and.w #255,d0
    add.w d0,d0
    adda.w d0,a1
    neg.w d0
    add.w d0,d0
    and.w #510,d0
    adda.w d0,a2
    lea offsets,a6
    move.w #0x001,0xffff8240.w
    move.l 12(a5),0xffff8242.w
    clr.w lettering
    cmpi.w #220,frame
    blo.s 6f
    cmpi.w #4960,frame
    blo.s 7f
6:  move.w #1,lettering
7:  moveq #0,d6
    moveq #2,d7
    cmpi.w #192,d5
    bhs.s row
    cmpa.l #cues,a5
    bne.s 1f
    lea cues+128,a5
1:  move.l -16(a5),a5
row:
    cmp.w d5,d6
    bne.s 1f
    move.l a5,a3
1:  move.w (a1),d0
    add.w (a2),d0
    adda.w d3,a1
    adda.w d4,a2
    lsl.w #6,d0
    add.w d1,d0
    lsr.w #6,d0
    add.w d2,d1
    and.w #504,d0
    lsr.w #2,d0
    btst #0,d6
    beq.s 5f
    or.w #128,d0
5:
    move.w (a6,d0.w),d0
    lea (a3,d0.w),a4
    dbra d7,overlay
    lea 10240(a4),a4
    moveq #2,d7
overlay:
    tst.w lettering
    beq.s blit
    cmpi.w #68,d6
    blo.s blit
    cmpi.w #124,d6
    bhs.s blit
    move.w d6,d0
    sub.w #68,d0
    mulu #80,d0
    lea cloth+61440,a4
    adda.w d0,a4
blit:
    .set column,0
    .rept 20
    move.l (a4)+,column(a0)
    .set column,column+8
    .endr
    lea 160(a0),a0
    addq.w #1,d6
    cmpi.w #192,d6
    bne row
finish:
    addq.w #1,frame
    cmpi.w #5120,frame
    bne.s 1f
    clr.w frame
1:  addq.w #1,meter+4
    clr.b busy
    bra wait
vbl:
    tst.b busy
    beq.s 1f
    addq.w #1,meter+6
1:  rte
exit:
    move.w #0x2700,sr
    lea 0xffff8800.w,a0
    moveq #10,d0
1:  move.b d0,(a0)
    move.b #0,2(a0)
    subq.w #1,d0
    cmpi.b #7,d0
    bne.s 1b
    movem.l (sp)+,d0-d7
    movem.l d0-d7,0xffff8240.w
    move.w (sp)+,d0
    lea 0xffff8201.w,a0
    movep.w d0,0(a0)
    move.b (sp)+,0xffff820a.w
    move.b (sp)+,0xffff8260.w
    move.b (sp)+,0xfffffa09.w
    move.b (sp)+,0xfffffa07.w
    move.l (sp)+,0x70.w
    move.w (sp)+,sr
    movem.l (sp)+,d2-d7/a2-a6
    rts
music:
    addq.w #1,meter+8
    lea 0xffff8800.w,a0
    lea score,a1
    moveq #0,d0
    move.w frame,d0
    divu #5,d0
    move.w d0,d1
    lsl.w #3,d1
    adda.w d1,a1
    swap d0
    moveq #0,d1
    move.b 6(a1),d1
    moveq #0,d2
1:  move.w (a1)+,d3
    move.b d2,(a0)
    move.b d3,2(a0)
    addq.w #1,d2
    lsr.w #8,d3
    move.b d2,(a0)
    move.b d3,2(a0)
    addq.w #1,d2
    cmpi.b #6,d2
    bne.s 1b
    move.b #6,(a0)
    move.b 1(a1),2(a0)
    move.b #7,(a0)
    move.b (a0),d3
    and.b #0xc0,d3
    or.b #0x38,d3
    btst #3,d1
    beq.s 2f
    cmpi.w #3,d0
    bhs.s 2f
    eor.b #0x12,d3
    bset #1,d1
2:  move.b d3,2(a0)
    moveq #0,d2
    lea volume,a2
3:  moveq #0,d3
    btst d2,d1
    beq.s 4f
    move.b (a2,d0.w),d3
4:  move.w d2,d4
    addq.w #8,d4
    move.b d4,(a0)
    move.b d3,2(a0)
    addq.w #5,a2
    addq.w #1,d2
    cmpi.w #3,d2
    bne.s 3b
    rts
volume: .byte 13,12,12,11,10, 11,10,9,8,7, 13,12,11,9,8
.even
meter: .ascii "DBG!"
    .word 0,0,0
    .word 0
lettering: .word 0
frame: .word 0
busy: .word 0
back: .long 0
front: .long 0
| Each cue points at a weave and gives two wave strides, shear, drift and inks.
.macro cue kind,s,t,l,v,c1,c2
    .long cloth+20480*\kind
    .word 2*\s,2*\t,\l,\v,\c1,\c2
.endm
cues:
    cue 0,1,2,2,2,0x754,0x246
    cue 1,2,3,4,-3,0x736,0x365
    cue 2,1,1,-1,3,0x763,0x315
    cue 0,3,1,5,4,0x267,0x742
    cue 2,1,2,0,-1,0x346,0x677
    cue 1,3,5,-4,4,0x724,0x574
    cue 2,2,3,6,-5,0x753,0x437
    cue 0,1,2,2,2,0x754,0x246
offsets:
    .set off,0
    .rept 128
    .word off
    .set off,off+80
    .endr
waves: .incbin "waves.bin"
tension: .incbin "tension.bin"
score: .incbin "score.bin"
cloth: .incbin "cloth.bin"
.bss
pages: .space 64256
