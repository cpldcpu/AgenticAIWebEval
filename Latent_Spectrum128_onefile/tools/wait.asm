; Exact waiting for raster code. It is on the include path: INCLUDE "wait.asm". The code has to be in a bank that the video chip never delays
; (2, 0, 4 or 6), otherwise the cycles are wrong.

; WAIT t: exactly t cycles, t = 0, 4 or at least 6; changes A and HL
        MACRO WAIT _t
        IF (_t) % 4 == 1
        ld a,r                  ; 9
        DUP ((_t) - 9) / 4
        nop
        EDUP
        ELSEIF (_t) % 4 == 2
        inc hl                  ; 6
        DUP ((_t) - 6) / 4
        nop
        EDUP
        ELSEIF (_t) % 4 == 3
        ld a,0                  ; 7
        DUP ((_t) - 7) / 4
        nop
        EDUP
        ELSE
        DUP (_t) / 4
        nop
        EDUP
        ENDIF
        ASSERT (_t) == 0 || (_t) == 4 || (_t) >= 6
        ENDM

; WAITLONG t: the same with a loop, t at least 60; changes A, DE and HL
        MACRO WAITLONG _t
        ld de,((_t) - 25) / 26  ; 10
.loop   dec de                  ; 6 + 4 + 4 + 12, the last time 7
        ld a,d
        or e
        jr nz,.loop
        WAIT (_t) - (26 * (((_t) - 25) / 26) + 5)
        ENDM
