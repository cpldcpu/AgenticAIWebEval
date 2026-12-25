"""The order on the disk. ('piece', part, memory area) is unpacked, ('call', part or None, label) is called, ('until', row) waits for the music."""
def script(only=None):
    P = lambda part, *areas: [('piece', part, a) for a in areas]; C = lambda part, label: [('call', part, label)]; U = lambda r: [('until', r)]
    s = P('beam', 'A') + P('title', 'A') + C('beam', 'run') + C('title', 'on') + C(None, 'mstart')
    s += P('board', 'A', 'B') + P('filament', 'A') + U('R_board') + C('title', 'off') + C('board', 'run') + C('filament', 'on')
    s += P('yoke', 'A', 'B', 'C') + P('phosphor', 'A') + U('R_rays') + C('yoke', 'run') + C('phosphor', 'on')
    s += P('lines', 'A') + P('room', 'A', 'B') + U('R_lines') + C('lines', 'run') + C('room', 'run')
    if only and only[-1] in ('filament', 'phosphor'): s = P(only[-1], 'A') + C(None, 'seek') + C(only[-1], 'on'); return C(None, 'black') + s + [('until', 'R_end+64')]
    if only: s = [c for c in s if c[1] in only]; k = next(i for i, c in enumerate(s) if c[0] == 'call'); s[k:k] = C(None, 'seek'); s[0:0] = C(None, 'black')
    return s
