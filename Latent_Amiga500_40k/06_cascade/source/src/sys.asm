; Cascade (Latent 06) startup, OS takeover/restore, memory allocation & Level-3 VBL IRQ.
; First function _start sits in .text.unlikely so linker places it at offset 0.

	xdef	_start
	xdef	sys_take
	xdef	sys_restore
	xdef	sys_close_wb
	xdef	sys_open_wb
	xdef	sys_alloc
	xdef	sys_free
	xdef	wait_vbl
	xref	main
	xref	vbl_irq
	xref	frame_count

	section	.text.unlikely,code
_start:
	movem.l	d2-d7/a2-a6,-(sp)
	jsr	main
	movem.l	(sp)+,d2-d7/a2-a6
	moveq	#0,d0
	rts

	section	.text,code

sys_take:
	movem.l	d2/a5/a6,-(sp)
	move.l	4.w,a6
	lea	gfxname(pc),a1
	moveq	#0,d0
	jsr	-552(a6)		; OpenLibrary("graphics.library", 0)
	move.l	d0,gfxbase
	move.l	d0,a6
	move.l	34(a6),oldview		; gb_ActiView
	sub.l	a1,a1
	jsr	-222(a6)		; LoadView(NULL)
	jsr	-270(a6)		; WaitTOF
	jsr	-270(a6)		; WaitTOF
	jsr	-456(a6)		; OwnBlitter
	jsr	-228(a6)		; WaitBlit
	move.l	4.w,a6
	jsr	-132(a6)		; Forbid

	; Check VBR on 68010+; stock A500 68000 uses VBR = 0
	moveq	#0,d0
	btst	#0,297(a6)		; AttnFlags low byte, AFF_68010
	beq.s	.novbr
	lea	getvbr(pc),a5
	jsr	-30(a6)			; Supervisor
.novbr:	move.l	d0,vbr

	lea	$dff000,a0
	move.w	$02(a0),olddma
	move.w	$1c(a0),oldint
	move.w	$10(a0),oldadk
	bsr.s	waitvb
	move.w	#$7fff,$9a(a0)		; disable all interrupts
	move.w	#$7fff,$9c(a0)		; clear pending requests
	move.w	#$7fff,$96(a0)		; disable all DMA
	move.l	vbr,a1
	move.l	$6c(a1),oldlev3
	move.l	#lev3,$6c(a1)
	move.w	#$c020,$9a(a0)		; INTEN + VERTB
	movem.l	(sp)+,d2/a5/a6
	rts

getvbr:	dc.l	$4e7a0801		; movec vbr,d0
	rte

waitvb:	move.l	$04(a0),d0
	and.l	#$1ff00,d0
	cmp.l	#303<<8,d0
	bne.s	waitvb
	rts

sys_restore:
	movem.l	d2/a6,-(sp)
	lea	$dff000,a0
	tst.w	$02(a0)			; dummy DMACONR read
.wb:	btst	#6,$02(a0)		; wait blitter finish
	bne.s	.wb
	clr.w	$2e(a0)			; clear COPCON before leaving
	move.w	#$7fff,$9a(a0)
	move.w	#$7fff,$9c(a0)
	move.w	#$7fff,$96(a0)
	moveq	#0,d0
	move.w	d0,$a8(a0)		; silence audio channels
	move.w	d0,$b8(a0)
	move.w	d0,$c8(a0)
	move.w	d0,$d8(a0)
	move.l	vbr,a1
	move.l	oldlev3,$6c(a1)
	move.l	gfxbase,a6
	move.l	38(a6),$80(a0)		; gb_copinit
	move.w	d0,$88(a0)		; COPJMP1
	move.w	oldadk,d0
	or.w	#$8000,d0
	move.w	#$7fff,$9e(a0)
	move.w	d0,$9e(a0)
	move.w	olddma,d0
	or.w	#$8000,d0
	move.w	d0,$96(a0)
	move.w	oldint,d0
	or.w	#$c000,d0
	move.w	d0,$9a(a0)
	move.l	oldview,a1
	jsr	-222(a6)		; LoadView(oldview)
	jsr	-270(a6)
	jsr	-270(a6)
	jsr	-462(a6)		; DisownBlitter
	move.l	4.w,a6
	jsr	-138(a6)		; Permit
	move.l	gfxbase,a1
	jsr	-414(a6)		; CloseLibrary
	movem.l	(sp)+,d2/a6
	rts

sys_alloc:
	move.l	a6,-(sp)
	move.l	4.w,a6
	move.l	8(sp),d0
	move.l	12(sp),d1
	jsr	-198(a6)		; AllocMem
	move.l	(sp)+,a6
	rts

sys_close_wb:
	move.l	a6,-(sp)
	move.l	4.w,a6
	lea	intname(pc),a1
	moveq	#0,d0
	jsr	-552(a6)		; OpenLibrary("intuition.library", 0)
	tst.l	d0
	beq.s	.cwb_out
	move.l	d0,a6
	jsr	-78(a6)			; CloseWorkBench()
	move.l	a6,a1
	move.l	4.w,a6
	jsr	-414(a6)		; CloseLibrary
.cwb_out:
	move.l	(sp)+,a6
	rts

sys_open_wb:
	move.l	a6,-(sp)
	move.l	4.w,a6
	lea	intname(pc),a1
	moveq	#0,d0
	jsr	-552(a6)
	tst.l	d0
	beq.s	.owb_out
	move.l	d0,a6
	jsr	-210(a6)		; OpenWorkBench()
	move.l	a6,a1
	move.l	4.w,a6
	jsr	-414(a6)
.owb_out:
	move.l	(sp)+,a6
	rts

sys_free:
	move.l	a6,-(sp)
	move.l	4.w,a6
	move.l	8(sp),a1
	move.l	12(sp),d0
	jsr	-210(a6)		; FreeMem
	move.l	(sp)+,a6
	rts

wait_vbl:
	move.w	frame_count,d0
.lp:	cmp.w	frame_count,d0
	beq.s	.lp
	rts

lev3:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	$dff01e,d0
	btst	#5,d0
	beq.s	.out
	jsr	vbl_irq
.out:	move.w	#$0020,$dff09c		; ack VERTB
	move.w	#$0020,$dff09c		; twice for fast bus write timing
	movem.l	(sp)+,d0-d1/a0-a1
	rte

gfxname:	dc.b	"graphics.library",0
intname:	dc.b	"intuition.library",0
	even

	section	.bss,bss
gfxbase:	ds.l	1
oldview:	ds.l	1
oldlev3:	ds.l	1
vbr:		ds.l	1
olddma:		ds.w	1
oldint:		ds.w	1
oldadk:		ds.w	1
