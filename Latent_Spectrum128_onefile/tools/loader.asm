; The loader of every one-file demo: loads the packed banks from tape and unpacks them. build.mjs puts the table behind it.
; It runs at $5E00-$5FFF, below the memory of the demo. Each entry of the table has eleven bytes:
;   page, load address, length, source, destination, routine
        ORG $5E00
load:   ld hl,table
next:   ld de,bankno
        ld bc,11
        ldir
        ld (load+1),hl
        ld a,(bankno)
        cp $ff
        jr z,go
        or $10                  ; the ROM of the 48K: it has the tape routine
        ld ($5b5c),a
        ld bc,$7ffd
        out (c),a
        ld ix,(at)
        ld de,(len)
        ld a,$ff
        scf
        call $0556              ; LD-BYTES
        jr nc,fail
        di
        ld hl,back
        push hl
        ld hl,(routine)
        push hl
        ld hl,(from)
        ld de,(to)
raw:    ret                     ; into the routine; a raw block has "raw" as its routine and is ready
back:   xor a
        out ($fe),a
        ei
        jr load
go:     di
        ld bc,$7ffd
        ld a,$10                ; bank 0 at $C000, the screen in bank 5
        out (c),a
        xor a
        out ($fe),a
        ld sp,$5e00
        jp start
fail:   rst $08                 ; "R Tape loading error"
        db $1a
bankno:   db 0
at:     dw 0
len:    dw 0
from:   dw 0
to:     dw 0
routine: dw 0
