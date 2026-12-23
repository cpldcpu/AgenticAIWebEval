# everything that is data: pictures (packed by tools/pack.c), sines, the knot, letters, the score -> src/data.h, src/pics.bin
import numpy as np,os,subprocess,sys
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); os.makedirs(D+'/../check',exist_ok=True); C=D+'/../check/'
import pics
for n,i in pics.pics.items(): i.tofile(C+n+'.raw')
subprocess.run([os.environ.get('GCC','D:/msys64/ucrt64/bin/gcc.exe'),'-O2','-w','-o',C+'pack.exe',D+'/tools/pack.c'],check=True,env={**os.environ,'PATH':'D:/msys64/ucrt64/bin;'+os.environ['PATH']})
print(subprocess.run([C+'pack.exe',C+'pics.bin',C+'logo.raw','320','-',C+'head.raw','160','-',C+'hall.raw','160','-',C+'burst.raw','160',C+'head.raw'],check=True,capture_output=True,text=True).stdout)
LH=pics.logo.shape[0]
s='// written by export.py\n#define LOGOH %d\n'%LH
def tab(n,t,v):
    global s; v=[int(round(float(x))) for x in v]; s+=f'static const {t} {n}[]={{{",".join(map(str,v))}}};\n'
tab('packed','u8',np.fromfile(C+'pics.bin','u1'))
q=np.arange(257)/256; tab('atn','u16',np.arctan(q)/(2*np.pi)*8192); tab('secant','u16',np.sqrt(1+q*q)*256)
tab('sine','s16',np.sin(np.arange(320)/256*2*np.pi)*16384)
# a third of a trefoil: place, normal, binormal (1/64 of the unit)
K=24; t=np.arange(K)/K*2*np.pi/3
f=lambda t: np.stack([np.sin(t)+2*np.sin(2*t),np.cos(t)-2*np.cos(2*t),-1.15*np.sin(3*t)],-1)
p=f(t); d=f(t+1e-4)-f(t-1e-4); d/=np.linalg.norm(d,axis=1)[:,None]; r=p*np.array([1,1,0]); n=r-(r*d).sum(1)[:,None]*d; n/=np.linalg.norm(n,axis=1)[:,None]; b=np.cross(d,n)
tab('knot','s8',np.concatenate([p*38,n*127,b*127],1).ravel())
# letters 5 x 7
F={'A':'0E11111F111111','B':'1E11111E11111E','C':'0E11101010110E','D':'1E11111111111E','E':'1F10101E10101F','F':'1F10101E101010','G':'0E11101713110F','H':'1111111F111111','I':'0E04040404040E','J':'0702020202120C','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11191513111111','O':'0E11111111110E','P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211','S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E','V':'11111111110A04','W':'11111115151B11','X':'11110A040A1111','Y':'11110A04040404','Z':'1F01020408101F','5':'1F101E0101110E','6':'0608101E11110E','.':'0000000000060600'[:14],' ':'0'*14}
L=[F.get(chr(c),'0'*14) for c in range(65,91)]+[F['5'],F['6'],F['.'],F[' ']]
tab('font','u8',[int(g[i*2:i*2+2],16) for g in L for i in range(7)])
def text(t): return [26+'56. '.index(c) if c in '56. ' else ord(c)-65 for c in t]
pages=[['THANKS TO', 'THE PEOPLE', 'WHOSE WORK', 'THIS INTRO', 'STANDS ON'], ['BLUEBERRY', 'SHRINKLER', '', 'BARTMAN', 'TOOLCHAIN'], ['VOLKER', 'AND FRANK', 'VASM', 'TONI', 'WINUAE'], ['DIRK', 'VAMIGA', '', 'MITHRENDAL', 'VAMIGAWEB'], ['CODE MUSIC', 'CLAUDE', 'OPUS 5.6', 'PICTURES', 'GPT IMAGE']]
tab('wall','u8',[c for p in pages for l in p for c in text(l.center(10))]); tab('title','u8',text('OVERLOAD'))
exec(open(D+'/score.py').read())
open(D+'/src/data.h','w').write(s)
