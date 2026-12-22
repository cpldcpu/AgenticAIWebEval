; Latent trackmo boot block (1024 bytes, written for this section).
; Kickstart calls it with A6 = ExecBase and A1 = the trackdisk IOStdReq. It reads one block of
; the disk that starts at byte 1024 (stage 2, the file table and the packed main program) into
; chip RAM, stops the motor and jumps to stage 2 with A0 = that block.
; build.mjs fills in LOADSIZE (offset 16) and the checksum (offset 4).

	dc.b	"DOS",0
	dc.l	0			; checksum, set by build.mjs
	dc.l	880			; root block
	bra.s	start			; offset 12
	dc.w	0
loadsize:
	dc.l	0			; offset 16: bytes to read from offset 1024 (a multiple of 512)

start:	move.l	a1,a5
	move.l	loadsize(pc),d0
	moveq	#2,d1			; MEMF_CHIP: Kickstart 1.3's trackdisk DMAs straight into the
					; buffer, and a slow RAM address would wrap into chip RAM
	jsr	-198(a6)		; AllocMem
	tst.l	d0
	beq.s	fail
	move.l	d0,a4
	move.w	#2,28(a5)		; CMD_READ
	move.l	loadsize(pc),36(a5)	; io_Length
	move.l	a4,40(a5)		; io_Data
	move.l	#1024,44(a5)		; io_Offset
	move.l	a5,a1
	jsr	-456(a6)		; DoIO
	tst.b	d0
	bne.s	fail
	move.w	#9,28(a5)		; TD_MOTOR off: our own loader turns it on again
	clr.l	36(a5)
	move.l	a5,a1
	jsr	-456(a6)
	move.l	a4,a0
	jmp	(a4)			; stage 2, never returns

fail:	moveq	#-1,d0			; Kickstart shows its insert-disk screen again
	rts
