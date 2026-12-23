; Latent Amiga 1200 framework (Kickstart 3.0+): entry point, system takeover/restore, memory, level-3 interrupt.
; Written for this production (no third-party code). C ABI: args on stack, d0/d1/a0/a1 scratch.

	xdef	_start
	xdef	sys_take
	xdef	sys_restore
	xdef	sys_alloc
	xdef	sys_free
	xref	main
	xref	vbl_interrupt
	xref	lev1
	xref	blit_next

	section	.text.unlikely,code
_start:					; must be the first code in the executable
	movem.l	d2-d7/a2-a6,-(sp)
	jsr	main
	movem.l	(sp)+,d2-d7/a2-a6
	moveq	#0,d0
	rts

	section	.text,code

; void sys_take(void)
sys_take:
	movem.l	d2/a5/a6,-(sp)
	move.l	4.w,a6
	lea	gfxname(pc),a1
	moveq	#0,d0
	jsr	-552(a6)		; OpenLibrary
	move.l	d0,gfxbase
	move.l	d0,a6
	move.l	34(a6),oldview		; gb_ActiView
	sub.l	a1,a1
	jsr	-222(a6)		; LoadView(NULL)
	jsr	-270(a6)		; WaitTOF
	jsr	-270(a6)
	jsr	-456(a6)		; OwnBlitter
	jsr	-228(a6)		; WaitBlit
	move.l	4.w,a6
	jsr	-132(a6)		; Forbid

	move.l	#$3111,d0		; instruction cache; on a 68030 also data cache, bursts, write allocate
	move.l	d0,d1
	jsr	-648(a6)		; CacheControl
	move.l	d0,oldcache
	lea	getvbr(pc),a5
	jsr	-30(a6)			; Supervisor
	move.l	d0,vecbase

	lea	$dff000,a0
	move.w	$02(a0),olddma
	move.w	$1c(a0),oldint
	move.w	$10(a0),oldadk
	bsr	waitvb
	move.w	#$7fff,$9a(a0)		; interrupts off
	move.w	#$7fff,$9c(a0)
	move.w	#$7fff,$96(a0)		; DMA off
	move.l	vecbase,a1
	move.l	$6c(a1),oldlev3
	move.l	#lev3,$6c(a1)
	move.l	$64(a1),oldlev1
	move.l	#lev1,$64(a1)
	bsr	agareset
	move.w	#$c064,$9a(a0)		; master, vertical blank, blitter, software
	movem.l	(sp)+,d2/a5/a6
	rts

getvbr:	dc.l	$4e7a0801		; movec vbr,d0
	rte

; what Kickstart 3 or our own show leaves in the AGA registers
agareset:
	move.w	#0,$1fc(a0)		; FMODE: 16-bit fetches
	move.w	#$0c00,$106(a0)		; BPLCON3: colour bank 0, upper bits, lores sprites
	move.w	#$0011,$10c(a0)		; BPLCON4: sprite colours from 16 on
	move.w	#$0020,$1dc(a0)		; BEAMCON0: PAL
	rts

waitvb:	move.l	$04(a0),d0
	and.l	#$1ff00,d0
	cmp.l	#303<<8,d0
	bne.s	waitvb
	rts

; void sys_restore(void)
sys_restore:
	movem.l	d2/a6,-(sp)
	lea	$dff000,a0
	tst.w	$02(a0)
.wb:	btst	#6,$02(a0)
	bne.s	.wb
	move.w	#$7fff,$9a(a0)
	move.w	#$7fff,$9c(a0)
	move.w	#$7fff,$96(a0)
	bsr	agareset
	moveq	#0,d0
	move.w	d0,$a8(a0)		; audio volumes 0
	move.w	d0,$b8(a0)
	move.w	d0,$c8(a0)
	move.w	d0,$d8(a0)
	move.l	vecbase,a1
	move.l	oldlev3,$6c(a1)
	move.l	oldlev1,$64(a1)
	move.l	gfxbase,a6
	move.l	38(a6),$80(a0)		; gb_copinit
	move.l	50(a6),$84(a0)		; gb_LOFlist: the first list jumps there
	move.w	d0,$88(a0)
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
	jsr	-222(a6)		; LoadView(old)
	jsr	-270(a6)
	jsr	-270(a6)
	lea	$dff000,a0
	bsr	agareset		; again: a frame of our list may have run
	jsr	-462(a6)		; DisownBlitter
	move.l	4.w,a6
	move.l	oldcache,d0
	move.l	#$3111,d1
	jsr	-648(a6)		; CacheControl: as before
	jsr	-138(a6)		; Permit
	move.l	gfxbase,a1
	jsr	-414(a6)		; CloseLibrary
	movem.l	(sp)+,d2/a6
	rts

; void *sys_alloc(u32 size, u32 flags)
sys_alloc:
	move.l	a6,-(sp)
	move.l	4.w,a6
	move.l	8(sp),d0
	move.l	12(sp),d1
	jsr	-198(a6)		; AllocMem
	move.l	(sp)+,a6
	rts

; void sys_free(void *p, u32 size)
sys_free:
	move.l	a6,-(sp)
	move.l	4.w,a6
	move.l	8(sp),a1
	move.l	12(sp),d0
	jsr	-210(a6)		; FreeMem
	move.l	(sp)+,a6
	rts

; level-3 interrupt: vertical blank calls vbl_interrupt() in C
; acks first: a frame that runs long then delays the next one instead of losing it
lev3:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	$dff01e,d0
	move.w	#$0070,$dff09c		; ack VERTB, COPER, BLIT
	move.w	#$0070,$dff09c
	move.w	d0,-(sp)
	btst	#6,d0
	beq.s	.noblit
	jsr	blit_next
.noblit:
	move.w	(sp)+,d0
	btst	#5,d0
	beq.s	.out
	jsr	vbl_interrupt
.out:	movem.l	(sp)+,d0-d1/a0-a1
	rte

gfxname:	dc.b	"graphics.library",0
	even

	section	.bss,bss
	cnop	0,4
gfxbase:	ds.l	1
oldview:	ds.l	1
oldlev3:	ds.l	1
oldlev1:	ds.l	1
vecbase:	ds.l	1
oldcache:	ds.l	1
olddma:		ds.w	1
oldint:		ds.w	1
oldadk:		ds.w	1
