| loader: moves the parts to their places in the 512 KB and starts them. The system is gone afterwards; space restarts the machine.
	.include "gen.inc"
	.include "map.inc"
	.include "body.inc"
	.text
	.equ	TMP,0x800
start:	clr.l	-(sp)
	move.w	#0x20,-(sp)			| Super
	trap	#1
	addq.l	#6,sp
	move.w	#0x2700,sr
	lea	0x80000,sp
	lea	parts(pc),a5
	lea	stage(pc),a0			| the copy loop itself must not be overwritten
	lea	0x7ff00-64,a1
	moveq	#15,d0
1:	move.l	(a0)+,(a1)+
	dbra	d0,1b
	lea	mover(pc),a0			| the mover and everything but the frames go to the bottom, where the system was
	lea	TMP.w,a1
	move.l	#(partsend-mover)/2,d0
	jmp	0x7ff00-64
stage:	move.w	(a0)+,(a1)+
	subq.l	#1,d0
	bne.s	stage
	jmp	TMP.w
mover:	adda.l	#partsend-parts,a5		| the frames
	lea	FRAMES,a1
	move.l	#FRLEN/2,d0
	cmpa.l	a1,a5
	bcs.s	3f
2:	move.w	(a5)+,(a1)+
	subq.l	#1,d0
	bne.s	2b
	bra.s	5f
3:	adda.l	#FRLEN,a5
	adda.l	#FRLEN,a1
4:	move.w	-(a5),-(a1)
	subq.l	#1,d0
	bne.s	4b
5:	lea	TMP+parts-mover,a0
	lea	dest(pc),a2
6:	move.l	(a2)+,d0
	beq.s	8f
	movea.l	(a2)+,a1
	move.l	d0,d1
	add.l	d1,d1
	lea	0(a0,d1.l),a3			| the next part
	cmpa.l	a1,a0
	bcc.s	7f
	adda.l	d1,a1				| upwards: from the end, the areas may overlap
	movea.l	a3,a0
9:	move.w	-(a0),-(a1)
	subq.l	#1,d0
	bne.s	9b
	bra.s	10f
7:	move.w	(a0)+,(a1)+
	subq.l	#1,d0
	bne.s	7b
10:	movea.l	a3,a0
	bra.s	6b
8:	jmp	BODY
dest:	.dc.l	MSIZE/2,M0,OSIZE/2,O0,TABLEN/2,TAB0,BODYLEN/2,BODY,ONCELEN/2,MH,0
parts:	.incbin	"bankm.bin"
	.incbin	"banko.bin"
	.incbin	"tab.bin"
	.incbin	"body.bin"
	.incbin	"once.bin"
partsend:
	.incbin	"frames.bin"
	.even
