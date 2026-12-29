"""Empty the opcode tables of all processors but the cycle-exact 68000 (14), so that the linker leaves their code out of the web build.
Usage: slim.py <cpustbl.c written by Hatari's gencpu> <output.c>"""
import re, sys
s = open(sys.argv[1]).read()
def cut(m):
    if m[2] == '14':
        return m[0]
    end = m[3].rstrip().rsplit('\n', 1)[-1]        # the last line ends the table
    return f'const struct cputbl op_smalltbl_{m[2]}[] = {{\n{end}\n}};'
s, n = re.subn(r'(const struct cputbl op_smalltbl_(\d+)\[\] = \{\n(.*?)\};)', cut, s, flags=re.S)
assert n > 10, 'the format of cpustbl.c has changed'
open(sys.argv[2], 'w').write(s)
