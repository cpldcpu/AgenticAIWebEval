; Latent trackmo runtime: entry from stage 2, one-way system takeover, memory, level-3 interrupt.
; Written for Latent (no third-party code). C ABI: args on the stack, d0/d1/a0/a1 scratch.
;
; Stage 2 jumps to _start with A0 = the disk's file table and A6 = ExecBase. The OS is still
; running then (trackdisk has just loaded us); main() allocates its memory with sys_alloc and
; calls sys_take, after which the demo owns the machine and never gives it back.

	xdef	_start
	xdef	sys_take
	xdef	sys_alloc
	xdef	sys_avail
	xdef	boot_table
	xdef	sys_vbr
	xref	main
	xref	vbl_interrupt

	section	.text.unlikely,code
_start:					; must be the first code in the first hunk
	move.l	a0,boot_table
	jsr	main
.hang:	bra.s	.hang			; main never returns

	section	.text,code

; void sys_take(void)
sys_take:
	movem.l	d2/a5/a6,-(sp)
	move.l	4.w,a6
	lea	gfxname(pc),a1
	moveq	#0,d0
	jsr	-552(a6)		; OpenLibrary
	move.l	d0,a6
	sub.l	a1,a1
	jsr	-222(a6)		; LoadView(NULL)
	jsr	-270(a6)		; WaitTOF
	jsr	-270(a6)
	jsr	-456(a6)		; OwnBlitter
	jsr	-228(a6)		; WaitBlit
	move.l	4.w,a6
	jsr	-132(a6)		; Forbid
	jsr	-120(a6)		; Disable (INTENA master off; we turn on only our own below)

	; vector base (68010+ only; a stock A500 has VBR = 0)
	moveq	#0,d0
	btst	#0,297(a6)		; AttnFlags low byte, AFF_68010
	beq.s	.novbr
	lea	getvbr(pc),a5
	jsr	-30(a6)			; Supervisor
.novbr:	move.l	d0,a1
	move.l	d0,sys_vbr		; for demos that install more vectors (VBR + $64: level 1, ...)

	lea	$dff000,a0
	bsr	waitvb
	move.w	#$7fff,$9a(a0)		; interrupts off
	move.w	#$7fff,$9c(a0)
	move.w	#$7fff,$96(a0)		; DMA off
	move.l	#lev3,$6c(a1)
	ifd	AGA			; Kickstart 3 leaves its own AGA modes and caches behind
	move.w	#0,$1fc(a0)		; FMODE: 16 bits, as on OCS
	move.w	#$0c00,$106(a0)		; BPLCON3: bank 0, sprites in lores
	move.w	#$0011,$10c(a0)		; BPLCON4: sprite colours from 16 on
	move.w	#$0020,$1dc(a0)		; BEAMCON0: PAL
	move.l	d1,-(sp)
	move.l	#$0009,d1		; 68020: instruction cache on and empty
	btst	#2,297(a6)		; AFF_68030
	beq.s	.cpu20
	move.l	#$3919,d1		; 68030: both caches on and empty, bursts, write allocate
.cpu20:	lea	setcacr(pc),a5
	jsr	-30(a6)
	move.l	(sp)+,d1
	endc
	move.w	#$c020,$9a(a0)		; master + vertical blank
	; CIA interrupts of the OS stay masked at the CIAs too
	move.b	#$7f,$bfed01		; CIA-A ICR: all off
	move.b	#$7f,$bfdd00		; CIA-B ICR: all off
	movem.l	(sp)+,d2/a5/a6
	rts

getvbr:	dc.l	$4e7a0801		; movec vbr,d0
	rte
	ifd	AGA
setcacr:	dc.l	$4e7b1002		; movec d1,cacr
	rte
	endc

waitvb:	move.l	$04(a0),d0
	and.l	#$1ff00,d0
	cmp.l	#303<<8,d0
	bne.s	waitvb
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

; u32 sys_avail(u32 flags)
sys_avail:
	move.l	a6,-(sp)
	move.l	4.w,a6
	move.l	8(sp),d1
	jsr	-216(a6)		; AvailMem
	move.l	(sp)+,a6
	rts

; level-3 interrupt: vertical blank calls vbl_interrupt() in C
; acks first: a frame that runs long then delays the next one instead of losing it
lev3:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	$dff01e,d0
	move.w	#$0070,$dff09c		; ack VERTB, COPER, BLIT
	move.w	#$0070,$dff09c
	btst	#5,d0
	beq.s	.out
	jsr	vbl_interrupt
.out:	movem.l	(sp)+,d0-d1/a0-a1
	rte

gfxname:	dc.b	"graphics.library",0
	even

	section	.bss,bss
	cnop	0,4			; vasm ELF sections are byte-aligned unless asked
boot_table:	ds.l	1
sys_vbr:	ds.l	1
