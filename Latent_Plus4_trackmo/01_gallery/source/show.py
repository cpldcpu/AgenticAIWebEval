"""The order on the disk: what is unpacked, what is called. 'off' waits until the label has been read and the music has reached the room."""


def script(only=None):
    s = []
    def exhibit(name, room, pieces, raw=(), entry='enter', then=()):
        if only and name not in only: return
        s.append(('label', name)); s.extend(('piece', room, p) for p in pieces); s.extend(('raw', *r) for r in raw); s.append(('off',)); s.append(('call', room, entry)); s.extend(then)
    exhibit('ENT', 'paint', ['P'], [('gen/paint_entrance.bin', 0x8000)], 'hang', [('until', 'E_ENT'), ('call', 'paint', 'take')])
    exhibit('DRUM', 'frieze', ['MEM', 'PRG'])
    exhibit('FLIP', 'portrait', ['MEM', 'PRG'])
    exhibit('MIRR', 'bust', ['MEM', 'PRG'])
    exhibit('DOTS', 'points', ['COL', 'PRG', 'TAB'])
    exhibit('WIRE', 'wire', ['PRG'])
    exhibit('FILL', 'planes', ['PRG'])
    exhibit('TEX', 'torus', ['CHR', 'PRG'])
    exhibit('TWIST', 'twist', ['LOW', 'MEM'])
    exhibit('PAINT', 'paint', ['P'], [('gen/paint_chameleon.bin', 0x8000)], 'hang', [('call', 'paint', 'change'), ('piece', 'floor', 'MA'), ('until', 'E_PAINT'), ('call', 'paint', 'take')])
    exhibit('FLOOR', 'floor', ([] if not only or 'PAINT' in only else ['MA']) + ['MB', 'LOW', 'P', 'P0', 'INI', 'S3', 'T8', 'T9'])
    exhibit('EXIT', 'paint', ['P'], [('gen/paint_exit.bin', 0x8000)], 'hang', [('until', 'R_EXIT+5'), ('call', 'paint', 'take')])
    for k, n in enumerate(('CODE', 'ART', 'THANKS')): s += [('label', n), ('until', f'R_EXIT+{7 + 2 * k}'), ('dim',)]             # the visitors' book
    s.append(('label', 'CLOSED'))
    return s
