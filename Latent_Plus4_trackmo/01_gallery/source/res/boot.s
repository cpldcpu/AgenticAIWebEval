; The starter: puts the resident part and the song in their places, starts the drive's program, then the script takes over.
        .include "res.inc"
        .include "disk.inc"
        .export start
        .segment "INIT"
start:  ldx #0
:       lda $2A00,x
        sta $1000,x
        inx
        bne :-
        inc :- +2
        inc :- +5
        lda :- +5
        cmp #$18
        bne :-
        jsr ld_init                     ; interrupts are off from here on
        sta $ff3f
        ldx #0
:       lda $3200,x
        sta $F000,x
        inx
        bne :-
        inc :- +2
        inc :- +5
        lda :- +5
        cmp #$FD
        bne :-
        ldx #$08                        ; everything of the resident part but the loader's
        lda #0
:       sta $00,x
        inx
        cpx #$40
        bne :-
        ldx #15
:       lda dbg,x
        sta $0340,x
        dex
        bpl :-
        lda #SBAR                       ; 0; for tests a later room
        sta mbar
        lda #SSECT
        sta sect
        inc mt
        jsr black
        jmp main
dbg:    .byte "DBG!",0,0,0,0,0,0,0,0,0,0,0,0
