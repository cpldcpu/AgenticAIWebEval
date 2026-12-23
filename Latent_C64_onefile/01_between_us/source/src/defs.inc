frame   = $0344                 ; debug block "DBG!": frame, overruns, last raster line of the work, then free words
overrun = $0346
endline = $0348
dbgfree = $034a
LINES   = 168
TOPLINE = 51
IRQLINE = 45
WAIT1   = 30
WOBSTEP = 6
TEXTCH  = $c800                 ; characters 0-79: the text, column by column, 16 lines each
        .macro PADDING
        nop
        nop
        nop
        .endmacro
