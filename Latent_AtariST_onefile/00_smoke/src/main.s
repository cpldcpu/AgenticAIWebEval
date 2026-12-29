| Latent Atari ST toolchain smoke test (not a production).
| The 16 colours as columns, one background colour per line on 64 lines (timer B, so the cycle-exact video is needed), a tone of 440 Hz
| and the DBG! meter that capture.mjs check reads.
| Build: node tools/build.mjs 00_smoke         -DSLOW=1: every eighth picture takes too long, check has to report it
	.text
	.equ	PERIOD,285			| 2.005 MHz / 16 / 440 Hz
start:	lea	stack,sp
	clr.l	-(sp)
	move.w	#0x20,-(sp)			| Super: the last call of TOS
	trap	#1
	addq.l	#6,sp
	move.w	#0x2700,sr
	move.b	#0,0xffff8260.w			| low resolution, 50 Hz
	move.b	#2,0xffff820a.w
	move.l	#screens+255,d0
	clr.b	d0
	move.l	d0,scr
	lsr.w	#8,d0
	move.b	d0,0xffff8203.w
	swap	d0
	move.b	d0,0xffff8201.w
	movem.l	palette,d0-d7
	movem.l	d0-d7,0xffff8240.w

	move.l	scr,a0				| 20 columns of 16 dots: colours 0 to 15, then 0 to 3
	moveq	#0,d0
1:	moveq	#0,d1
	move.w	d0,d1
	divu	#20,d1
	swap	d1
	and.w	#15,d1
	moveq	#3,d2
2:	lsr.w	#1,d1
	scs	d3
	ext.w	d3
	move.w	d3,(a0)+
	dbra	d2,2b
	addq.w	#1,d0
	cmp.w	#20*200,d0
	bne.s	1b

	lea	0xffff8800.w,a0			| channel A: the tone, volume 12
	move.b	#0,(a0)
	move.b	#PERIOD&255,2(a0)
	move.b	#1,(a0)
	move.b	#PERIOD>>8,2(a0)
	move.b	#7,(a0)
	move.b	#0xfe,2(a0)
	move.b	#8,(a0)
	move.b	#12,2(a0)

	clr.b	0xfffffa07.w			| only timer B: it counts the lines of the picture
	clr.b	0xfffffa09.w
	move.w	#-1,lastpic
	move.l	#timerb,0x120.w
	move.l	#vbl,0x70.w
	bset	#0,0xfffffa07.w
	bset	#0,0xfffffa13.w
	bclr	#3,0xfffffa17.w			| automatic end of interrupt
	move.w	#0x2300,sr

main:	move.w	vcount,d0
1:	stop	#0x2300				| STOP, not a loop: the interrupt then always comes on the same cycle
	cmp.w	vcount,d0
	beq.s	1b
	.ifdef	SLOW
	and.w	#7,d0
	bne.s	2f
	move.w	#20000,d1
3:	dbra	d1,3b
2:
	.endif
	addq.w	#1,meter+4			| a picture is ready
	bra.s	main

vbl:	addq.w	#1,vcount
	addq.w	#1,meter+8			| the music would be called here
	move.w	meter+4,d0
	beq.s	1f				| nothing drawn yet
	cmp.w	lastpic,d0
	bne.s	1f
	addq.w	#1,meter+6			| no new picture since the last interrupt: late
1:	move.w	d0,lastpic
	clr.b	0xfffffa1b.w
	move.b	#64,0xfffffa21.w		| after 64 lines
	move.b	#8,0xfffffa1b.w
	move.w	#0,line
	move.w	palette,0xffff8240.w
	rte
timerb:	movem.l	d0/a0,-(sp)
	move.w	line,d0
	cmp.w	#64,d0
	bge.s	2f
	tst.w	d0
	bne.s	1f
	clr.b	0xfffffa1b.w			| from now on every line
	move.b	#1,0xfffffa21.w
	move.b	#8,0xfffffa1b.w
1:	addq.w	#1,line
	lsr.w	#3,d0
	add.w	d0,d0
	lea	bars,a0
	move.w	0(a0,d0.w),0xffff8240.w
	movem.l	(sp)+,d0/a0
	rte
2:	move.w	palette,0xffff8240.w
	clr.b	0xfffffa1b.w
	movem.l	(sp)+,d0/a0
	rte

	.even
palette:.dc.w	0x000,0x700,0x070,0x770,0x007,0x707,0x077,0x777,0x333,0x500,0x050,0x550,0x005,0x505,0x055,0x555
bars:	.dc.w	0x100,0x200,0x300,0x400,0x410,0x420,0x430,0x440
meter:	.ascii	"DBG!"
	.dc.w	0,0,0,0				| pictures drawn, pictures late, music calls, free
	.bss
	.even
scr:	.ds.l	1
vcount:	.ds.w	1
lastpic:.ds.w	1
line:	.ds.w	1
	.ds.l	256
stack:	.ds.l	1
screens:.ds.b	32000+256
